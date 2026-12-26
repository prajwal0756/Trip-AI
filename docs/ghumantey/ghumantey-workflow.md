# Ghumantey Workflow & Change Log

This file explains, in simple language, what we are building, in what order, and every change we
make to the project. Anyone should be able to read it without knowing how to code.

**Rule for every day:** write down what was added, changed, or removed, why it was needed, and how
it was checked — before committing the day's work.

---

## Current Status

- **Phase:** 20-day MVP build
- **Branch:** `mvp/20-day-build`
- **Baseline commit:** `a8f43bc` — `chore: snapshot pre-MVP baseline`
- **Baseline tag:** `pre-mvp-baseline`
- **Completed:** Day 0 (baseline snapshot), Day 1 (D1-01 to D1-05), Day 2 (D2-01 to D2-06),
  Day 3 (D3-01, D3-03, D3-04; D3-02 partially prepared and waiting for real owner photos
  plus Cloudinary credentials), Day 4 (D4-01 to D4-04 — local trip planner, fallback,
  request logging, and 25-query baseline evaluation), and Day 5 (D5-01 to D5-04 — unified
  guest `/planner` page, result cards with feedback and minimal Add to Trip, loading/error/
  offline/empty states, route consolidation, and mock chat removal)
- **Next:** Day 6 — full saved-trips CRUD and My Trips page (D6-01), expanding the Day 5
  minimal Add to Trip draft bridge into real multiple-destination trip planning
- **Git note:** Development stays local on `mvp/20-day-build` (Day 1–5 verified locally; no
  push until the user asks). GitHub rejected the earlier branch push because the saved token
  lacks the `workflow` scope needed to upload the CI file. The user will push later.

---

## Day 0 — Safe Starting Point (Before Building)

Before changing anything, we saved the current project state so we can compare or return to it.

### What changed

| File / item | Action | Plain-language reason |
|---|---|---|
| Removed unused `.bak`, notebook checkpoint, and backup JSX files (see list below) | Removed | They were old copies or editor leftovers not used by the app. Keeping them makes the project confusing and messy. |
| `src/components/layout/Navbar.jsx` | Saved as-is in baseline commit | Already had uncommitted edits; saved them unchanged before starting MVP work. |
| `src/pages/public/Home.jsx` | Saved as-is in baseline commit | Same as above. |

Files removed in the baseline snapshot commit `a8f43bc`:

- `backend/app/main.py.bak`
- `backend/ml/.ipynb_checkpoints/embeddings-checkpoint.ipynb`
- `backend/ml/embeddings/.ipynb_checkpoints/embeddings-checkpoint.ipynb`
- `backend/ml/embeddings/.ipynb_checkpoints/test_embedding-checkpoint.py`
- `backend/ml/embeddings/embedding_service.py.bak`
- `backend/requirements.txt.bak`
- `destination_similarity.pkl` (unused root copy only; the real model file in
  `backend/app/ai/recommendation/` is kept)
- `nlp/layers/layer2_semantic.py.bak`
- `src/api/client.js.bak`
- `src/pages/public/Destinations_backup.jsx`

### What was kept on purpose

- `tripai_backup.sql` and `trip_ai`
- All destination images
- `backend/app/ai/recommendation/destination_similarity.pkl`
- The mock AI assistant chat widget — it stays until Day 5, when the real trip planner replaces it

---

## Day 1 — Stable Foundation (Audit, Setup, Safety Net)

### In simple words

Day 1 was about making the project safe and predictable to work on. We wrote down what currently
works and what is broken, protected the live database with a backup, made the backend easier to
run and monitor, added a proper database-migration system, added automated tests, and created a
CI pipeline that checks every push. We did not start changing the visible user experience yet —
that starts on Day 2.

### Task checklist

| Task | What it covers | Status | How it was checked |
|---|---|---|---|
| D1-01 | Freeze MVP scope and write the baseline audit | Done | `docs/ghumantey/audit/MVP_BASELINE_AUDIT.md` lists working, broken, mock features, MVP cut, and launch gate. Baseline commit and tag created. |
| D1-02 | Remove verified dead files and rewrite setup instructions | Done | 8 dead files removed; `README.md` and `backend/README.md` rewritten with verified setup steps. |
| D1-03 | Check env/secrets, back up database, restrict CORS, add `/health` and structured logs | Done | `/health` returned 200 with database ok; CORS preflight passed; secret scan found nothing committed; backup restore tested on local PostgreSQL with matching row counts. |
| D1-04 | Add Alembic migration baseline, pytest tests, and CI | Done | `alembic upgrade head` and `downgrade base` worked on a fresh test database; 7 pytest tests passed; frontend build passed; GitHub Actions workflow created. |
| D1-05 | Final verification | Done | Health check, backup restore, pytest, frontend build, git status, and diff reviewed. |

---

### All changes made on Day 1

#### 1. Documentation and planning files

| File | Action | What it does |
|---|---|---|
| `docs/ghumantey/audit/MVP_BASELINE_AUDIT.md` | Added | Complete snapshot of the project before MVP work, including database counts, broken/mock features, MVP scope cut, launch gate, and Day 1 exit result. |
| `docs/ghumantey/ghumantey-workflow.md` | Added | This plain-language change log and workflow guide. |
| `docs/ghumantey/notion_import/*.csv` | Added | Seven Notion-ready tables: Epics, MVP Tasks (82), Post-MVP Tasks (72), Milestones (14), KPIs (20), Risks (15), and PRD Gap Audit (18). |
| `docs/ghumantey/Ghumantey_Notion_Import.zip` | Added | Zip copy of the Notion CSV files for easy import or sharing. |
| `README.md` | Changed | Replaced old/mixed setup instructions with a clear verified local setup, documented new environment variables, added health check, test, and migration commands, and linked the audit/workflow docs. |
| `backend/README.md` | Changed | Was an empty file. Now gives quick backend setup, commands, and documentation links. |

#### 2. Environment, security, health check, and logging

| File | Action | What it does |
|---|---|---|
| `backend/.env.example` | Changed | Now lists all supported settings: environment, log level, SQL debug switch, CORS origins, database URL, JWT settings, and optional AI service settings. Contains only placeholder values. |
| `backend/app/core/config.py` | Changed | Reads environment settings in one place, including configurable CORS origins and logging level. Old variable names still work so existing code does not break. |
| `backend/app/main.py` | Changed | App title now says “Ghumantey API”; CORS uses the settings allowlist; added `/health` endpoint that checks the database; added request logging middleware; updated root message. |
| `backend/app/core/logging.py` | Added | Writes logs as structured JSON lines so they are easy to read and search in hosting dashboards. |
| `backend/app/middleware/request_logging.py` | Added | Logs each request with method, path, status, duration, and a request ID. Adds `X-Request-ID` response header. Does not log secrets or passwords. |
| `backend/app/core/database.py` | Changed | Stops printing every SQL query by default (`echo` now follows `SQL_ECHO`), adds connection health check before reuse, and supports isolated SQLite test databases. |
| `.gitignore` | Changed | Ignores local database backups (`backups/`, `*.dump`) and test/coverage output (`.pytest_cache/`, `.coverage`, `htmlcov/`). |
| `backups/neon_pre_mvp_20261223_153739.sql` | Created locally (not committed) | Full backup of the Neon database before Day 1 work. Restore was tested in a temporary local database and row counts matched. |

#### 3. Database models and migrations

| File | Action | What it does |
|---|---|---|
| `backend/app/models/__init__.py` | Changed | Registers all models, including the models for existing database tables that were previously missing. |
| `backend/app/models/activity.py` | Changed | Added the existing `created_at` timestamp field so the model matches the real database. |
| `backend/app/models/category.py` | Changed | Added the existing `created_at` timestamp field so the model matches the real database. |
| `backend/app/models/destination_image.py` | Changed | Added the existing `uploaded_at` timestamp field so the model matches the real database. |
| `backend/app/models/favorite.py` | Added | Represents the existing `favorites` table so migrations are complete. |
| `backend/app/models/destination_embedding.py` | Added | Represents the existing `destination_embeddings` table so migrations are complete. |
| `backend/app/models/sentiment_analysis.py` | Added | Represents the existing `sentiment_analysis` table so migrations are complete. |
| `backend/alembic.ini` | Added | Alembic configuration. Database URL is filled from app settings, not stored in this file. |
| `backend/migrations/env.py` | Added | Connects Alembic to the app’s models and database URL, supports offline SQL generation and SQLite batch mode. |
| `backend/migrations/versions/b11b5cb7fff1_baseline_current_schema.py` | Added | Baseline migration that creates all 14 existing tables. Applies and rolls back cleanly on a fresh test database. |
| `backend/migrations/script.py.mako`, `backend/migrations/README` | Added | Standard Alembic scaffolding for future migrations. |

**Note:** The existing Neon database was created before Alembic. Do not run
`alembic upgrade head` on it directly. Check the schema matches the baseline and use
`alembic stamp head` first. `alembic upgrade head` is for fresh databases and future migrations.

#### 4. Tests, dependencies, and CI

| File | Action | What it does |
|---|---|---|
| `backend/requirements.txt` | Changed | Added pinned `alembic==1.20.1`. |
| `backend/requirements-dev.txt` | Added | Development/test dependencies: pytest, pytest-cov, httpx. |
| `backend/requirements-ci.txt` | Added | Lighter CI dependency list (skips heavy ML libraries) so CI installs quickly while still importing the API. |
| `backend/pytest.ini` | Added | Tells pytest to run only `backend/tests` with the backend folder on the import path. |
| `backend/tests/conftest.py` | Added | Creates an isolated temporary SQLite database and safe test settings before importing the app. Never touches Neon. |
| `backend/tests/test_health.py` | Added | Tests root endpoint, `/health`, request ID header, and CORS preflight. |
| `backend/tests/test_auth_baseline.py` | Added | Tests register → login → `/auth/me`, invalid email, duplicate email, and wrong password. |
| `backend/tests/test_migrations.py` | Added | Tests that the baseline migration upgrades and downgrades cleanly on an empty temporary database. |
| `backend/tests/__init__.py` | Added | Marks tests as a package. |
| `.github/workflows/ci.yml` | Added | GitHub Actions CI: runs backend pytest with coverage on Ubuntu + Python 3.13, and runs frontend `npm ci` + `npm run build` on Node 22. |

#### 5. Dead files removed

| File | Action | Why |
|---|---|---|
| `backend/test.py` | Removed | Unreferenced manual script printing recommendations; replaced by proper pytest tests. |
| `backend/app/models/ recommendation_history.py` | Removed | Empty file with an accidental leading space in its name; nothing used it. |
| `backend/app/models/homestay_image.py` | Removed | Empty placeholder; nothing used it. A real homestay image model will be added with the Day 3/15 schema work. |
| `backend/app/middleware/auth.py` | Removed | Empty file; nothing used it. |
| `backend/app/ai/embedding.py` | Removed | Empty file; nothing used it. |
| `backend/app/ai/recommendation_utils.py` | Removed | Empty file; nothing used it. |
| `backend/app/ai/sentiment.py` | Removed | Empty file; nothing used it. |
| `backend/app/ai/similarity.py` | Removed | Empty file; nothing used it. |

Also deleted local generated files that were never tracked: `backend/.coverage` and `.DS_Store`.

---

### How to check Day 1 yourself

```bash
# 1. Backend health (with backend running on port 8000)
curl http://127.0.0.1:8000/health
# Expected: {"status":"ok", ..., "database":"ok"}

# 2. Backend tests (uses temporary SQLite, never production)
cd backend
python -m pytest
# Expected: 7 passed

# 3. Frontend production build
cd ..
npm run build
# Expected: build completes successfully

# 4. Migration test on a fresh database
cd backend
DATABASE_URL=sqlite:////tmp/ghumantey_check.db python -m alembic upgrade head
DATABASE_URL=sqlite:////tmp/ghumantey_check.db python -m alembic downgrade base
```

### Verification results on Day 1

- `/health` → HTTP 200, `status: ok`, `service: Ghumantey API`, `database: ok`.
- CORS preflight from `http://localhost:5173` → HTTP 200 with matching allow-origin header.
- Backup restore → all 14 tables restored; row counts matched Neon snapshot exactly.
- Secret scan → only `backend/.env.example` is tracked; no private keys or tokens found.
- `python -m pytest` → **7 passed** (health, CORS, auth flow, validation, and migration tests).
- `npm run build` → production build completed (Vite 5.4.21).
- Alembic → fresh SQLite upgrade/downgrade passed; offline PostgreSQL SQL generation passed.
- CI workflow YAML parsed with two jobs: `backend` and `frontend`.
- Working tree reviewed before commit; no production data or secrets included.

---

## Day 2 — Fix Visible Auth, Branding, Navigation, Profile and Theme Problems

### In simple words

Day 2 fixed the problems a normal visitor or account holder sees first. Navigation links are now
readable on every page, the brand name is consistently **GhumAntey**, new users can actually
register as a homestay owner, fake demo login buttons are gone, profile details are saved to the
real database, and the broken theme picker was removed so it cannot crash the page.

### Task checklist

| Task | What it covers | Status | How it was checked |
|---|---|---|---|
| D2-01 | Fix navbar contrast and mobile menu on every route | Done | Non-home desktop/mobile links now use dark ink text with dark terracotta active/hover states on the cream navbar; home page keeps white text over the dark hero. |
| D2-02 | Unify GhumAntey brand across the app | Done | Page title/meta, footer, login, register, home, about, planner and preferences copy updated; no user-facing “TripAI” text remains. |
| D2-03 | Accept traveller/owner role on registration | Done | Backend accepts `traveler`/`traveller`/`user`/`owner`, stores owner as `owner` and travellers as `user`, rejects invalid roles with 422; Register UI now sends the chosen role; tests cover both roles. |
| D2-04 | Remove fake demo credentials or seed real ones | Done | Removed the non-working demo login buttons and the unused mock users file containing the fake demo emails. |
| D2-05 | Add profile GET/PATCH API and persist profile edits | Done | Added `PATCH /auth/me`; profile page and owner settings share one form that saves full name, phone, and avatar URL through the API; `/auth/me` returns saved values after refresh/relogin; avatar is null-safe with initials fallback. |
| D2-06 | Fix or hide theme controls; one theme source of truth | Done | Removed the broken theme selector from both profile pages, removed the unused second theme system, removed the empty ThemeProvider wrapper, and deleted unused theme components/hooks. App stays on its single light design. |

### Changes made on Day 2

| File | Action | What it does |
|---|---|---|
| `src/components/layout/Navbar.jsx` | Changed | Rewrote nav link styles so non-home pages use readable dark text on cream instead of invisible white text; fixed mobile menu link colors; renamed “TripAI Assistant” to “AI Trip Planner”; removed the duplicate unstyled mobile assistant link; added mobile menu accessibility attributes. |
| `src/components/layout/Footer.jsx` | Changed | Copyright now says GhumAntey; “List your homestay” link pre-selects owner registration. |
| `index.html` | Changed | Page title and meta description now use GhumAntey branding. |
| `src/pages/public/Home.jsx` | Changed | Replaced all TripAI/Ghumantey copy with GhumAntey and “AI Trip Planner”. |
| `src/pages/public/About.jsx` | Already correct | Already used GhumAntey; no change needed on Day 2. |
| `src/pages/public/Login.jsx` | Changed | Logo changed to GhumAntey; removed fake demo-account buttons and their hardcoded credentials. |
| `src/pages/public/Register.jsx` | Changed | Logo changed to GhumAntey; selected role is now sent to the backend; supports pre-selecting owner from the footer link; role buttons have accessible pressed state. |
| `src/pages/public/AIAssistant.jsx` | Changed | User-facing assistant heading, helper text, and fallback descriptions now say GhumAntey. |
| `src/pages/traveler/RecommendationForm.jsx` | Changed | User-facing copy now says GhumAntey instead of TripAI. |
| `src/pages/traveler/TripAIAssistant.jsx` | Changed | Chat copy now says GhumAntey AI Planner; mock reply behavior is intentionally still present until Day 5. |
| `src/components/shared/ProfileSettings.jsx` | Added | Shared traveller/owner profile form: edits full name, phone number, and avatar URL; email is read-only; shows saved values; falls back to initials when no photo exists or image fails; shows inline errors and toast on success. |
| `src/pages/traveler/Profile.jsx` | Changed | Now uses the shared `ProfileSettings` component; theme selector removed. |
| `src/pages/owner/OwnerProfile.jsx` | Changed | Now uses the same shared `ProfileSettings` component as travellers; theme selector removed. |
| `src/context/AuthContext.jsx` | Changed | Registration sends `role`; profile update calls `PATCH /auth/me` and updates the logged-in user; normalises phone/avatar/joined date; formats API validation errors nicely. |
| `src/context/AppContext.jsx` | Changed | Removed the duplicate local-only dark-mode state and effect. |
| `src/main.jsx` | Changed | Removed the empty `ThemeProvider` wrapper. |
| `src/context/ThemeContext.jsx` | Removed | Was a non-functional stub returning `theme: 'light'` with no `setTheme`, which caused the crash. |
| `src/hooks/useTheme.js` | Removed | Only existed for the broken theme context. |
| `src/components/ThemeToggle.jsx` | Removed | Unused theme toggle tied to the broken context. |
| `src/components/shared/ThemeSelector.jsx` | Removed | Unused old theme selector. |
| `src/data/users.js` | Removed | Unused mock users file containing fake demo emails/passwords. |
| `backend/app/schemas/user.py` | Changed | Added role validation on registration (traveller/owner, invalid rejected), added `UserUpdate` schema, added `profile_image` and `created_at` to `UserResponse`. |
| `backend/app/schemas/auth.py` | Changed | Removed duplicate `UserResponse` and unused registration schema so there is one user response shape. |
| `backend/app/services/auth_service.py` | Changed | Saves the chosen role (`owner` or `user`); added `update_user_profile` for name, phone, and avatar updates. |
| `backend/app/api/auth.py` | Changed | Uses the single user response schema; added protected `PATCH /auth/me` endpoint for profile updates. |
| `backend/tests/test_auth_baseline.py` | Changed | Added tests for owner registration, traveller registration, invalid role rejection, profile save + relogin persistence, partial profile update/avatar clear, and auth/validation failures. |

### Verification results on Day 2

- Backend tests: **13 passed**.
- Frontend production build: passed (`vite build`, 2.63s).
- Live temporary API check: registered an owner, logged in, updated name/phone/avatar via
  `PATCH /auth/me`, and fetched the saved values from `GET /auth/me`.
- Local backend restarted on port 8000 with `/health` returning `status: ok`.
- Search confirmed no user-facing “TripAI” copy remains in the frontend. Remaining occurrences
  are only internal component/file names, mock-data comments, and CSS comments.
- Fake demo login buttons and fake demo user file removed.

---

## Day 2 Follow-up — Restore “Trip AI Assistant” and Add “Create Trip Plan” Entry Point

### In simple words

The real Trip AI Assistant feature was still in the code, but Day 2 had renamed it to “AI
Trip Planner” and the Home page button pointed to the old preference form instead of the AI
assistant page. This follow-up restores the **Trip AI Assistant** name and flow everywhere.
Now a traveller can type a natural-language query, see destination recommendations from the AI
model, and choose **Create trip plan** on a recommended destination or on the destination detail
page to open a simple day-by-day trip plan draft.

### What changed in this follow-up

| File | Action | What it does |
|---|---|---|
| `src/components/layout/Navbar.jsx` | Changed | Restored the navigation label from “AI Trip Planner” to “Trip AI Assistant”. |
| `src/components/layout/Footer.jsx` | Changed | Footer “Explore” link now says “Trip AI Assistant” and points to `/ai-assistant`. |
| `src/pages/public/Home.jsx` | Changed | The Home AI section button now says “Try Trip AI Assistant →” and opens `/ai-assistant` instead of the old `/recommendations` form. |
| `src/pages/public/AIAssistant.jsx` | Changed | Page heading is restored to “Trip AI Assistant”; copy now explicitly says the AI model recommends destinations; each recommendation card and the top match now show a primary “Create trip plan →” button alongside “Explore destination”. The last query and recommendation results are remembered for this browser tab so “Back to Trip AI Assistant” returns to the same recommendations instead of asking for the query again. |
| `src/App.jsx` | Changed | Removed the duplicate `/ai-assistant` route that mounted the mock chat under the traveller layout, so the real AI recommendation page always renders; added the protected `/trip-plan` route. |
| `src/pages/traveler/TripPlan.jsx` | Added | New day-by-day trip plan draft page: shows the selected destination, rough budget, best season, duration controls, suggested morning/afternoon/evening items, editable daily notes, save draft, print/PDF, and links back to the assistant or destination. Saves drafts in this browser for now. “Back to Trip AI Assistant” and “Find more destinations” pass the original query and ask the assistant to restore the saved recommendation results immediately, with no second AI request. |
| `src/routes/ProtectedRoute.jsx` | Changed | Waits for the login session check to finish before redirecting, so refreshing or returning directly to `/trip-plan` does not wrongly bounce the user to the login page. |
| `src/pages/public/DestinationDetails.jsx` | Changed | Added a “Create trip plan →” button in the “Plan your visit” sidebar. |
| `src/pages/public/Login.jsx` | Changed | After login, preserves the original URL query string and page state so a user returning from a protected trip plan link lands on the right page. |
| `src/pages/traveler/TripAIAssistant.jsx` | Changed | Copy restored to “Trip AI Assistant”. The mock chat file is kept on disk until Day 5 as planned, but it is no longer mounted on `/ai-assistant`. |

### Important note about trip plan saving

This first version of the trip plan is a working **browser-only draft** so the
query → recommendations → create plan flow is usable immediately. It does not write to the
database yet. On Day 6, the planned `saved_trips` / `trip_items` API and My Trips page will
replace the browser-only draft with real account saving, multiple destinations, and shareable
plans.

### Verification results for this follow-up

- Backend tests: **13 passed**.
- Frontend production build: passed (`vite build`, 3.20s).
- Live browser check: logged in, opened `/ai-assistant?q=Peaceful%20trip%20near%20Pokhara`,
  received **10 destination recommendations** from the AI service, clicked “Create trip plan →”,
  and reached `/trip-plan?destination=266&days=1` with the editable day-by-day draft.
- Back navigation check: clicked “Back to Trip AI Assistant” from the trip plan; the browser
  returned to `/ai-assistant?q=Peaceful%20trip%20near%20Pokhara` with the same query in the box,
  the same **10 recommendations** visible, and **no new `POST /ai/query` request** (request count
  stayed at 8 before and after).
- AI service check: `POST /ai/query` returned `response_type: recommendation` with ranked
  destination results.
- Duplicate `/ai-assistant` route removed; the mock chat component file remains until Day 5.

---

## Day 3 — Data QA, Image Upload Service, and MVP Schema Migration

### In simple words

Day 3 made the travel data safer to trust and prepared the database and photo pipeline for the
rest of the MVP. We checked every destination and homestay record, wrote a QA report, hid one
duplicate homestay, and linked active homestays to the nearest destination so destination pages
can show nearby stays. We fixed misleading rating wording so imported scores are clearly marked
as initial/imported scores instead of pretending they are GhumAntey traveller reviews. We also
built the Cloudinary photo upload service with real file-type and 5 MB size checks, added the
owner verification and trip/inquiry/recommendation tables to the database, and tested the
migration with a fresh backup and a full local PostgreSQL rehearsal.

Pilot homestay photos (D3-02) are **not** finished because there are no real owner-approved
homestay photos and no Cloudinary credentials yet. We did not invent or use stock photos. The
upload service and a manifest-based seeding script are ready for when both are available.

### Task checklist

| Task | What it covers | Status | How it was checked |
|---|---|---|---|
| D3-01 | Destination/homestay QA report, safe fixes/quarantine, rating wording correction | Done | Added `backend/scripts/data_qa.py` and `docs/ghumantey/audit/D3_DATA_QA_REPORT.md`. Checked 1,723 destinations and 273 homestays: 0 destination duplicates, 0 blank category/activity mappings, 0 invalid coordinates; 1,421 destinations still need real photos; 1 duplicate homestay group found. Quarantined duplicate `GDK031` (kept owner-linked `GDK003`), linked 272 active homestays to their nearest destination, and labelled imported ratings across cards and details. |
| D3-02 | Homestay image storage and real photos for 5–10 pilot homestays | In progress — blocked | Storage upload service and `backend/scripts/seed_homestay_images.py` are ready, but `homestay_images` has 0 rows because real pilot photos and Cloudinary credentials are not available yet. No fake/stock photos were added. |
| D3-03 | Image upload service with JPG/PNG/WEBP and ≤5 MB validation | Done | Added `POST /uploads/images` (owner/admin only). Real file signatures are checked, not filenames; bad type returns 415, oversized returns 413, missing storage config returns 503. Mocked tests cover success, authorisation, bad type, oversized file, and unconfigured storage. Live API check returned 415 for bad image and 503 without credentials. |
| D3-04 | MVP schema migration: verification fields, `homestay_images`, `inquiries`, `saved_trips`, `recommendation_logs` | Done | Added migration `d3a1f4c2b9e0` (also adds `trip_items` needed by Day 6). Fresh SQLite upgrade/downgrade passed; restored the Day 3 backup into local PostgreSQL, stamped baseline, upgraded and downgraded successfully, then applied to Neon after a fresh backup. Verified 20 tables, 272 active homestays, 272 linked to a destination, and `GDK031` inactive. |

### Visual summary of Day 3 changes

```mermaid
flowchart TD
    subgraph Before["Before Day 3"]
        B1[1,723 destinations and 273 homestays]
        B2[No homestay verification fields or homestay photo table]
        B3[Ratings looked like real traveller reviews]
        B4[Homestays found by district only]
        B5[Owner account role existed, but no real owner listing backend]
    end

    subgraph After["After Day 3"]
        A1[QA report created: duplicate GDK031 quarantined]
        A2[272 active homestays linked to nearest destination]
        A3[Upload API validates JPG/PNG/WEBP up to 5MB and stores via Cloudinary]
        A4[homestay_images table ready for cover and gallery photos]
        A5[New tables: inquiries, saved_trips, trip_items, recommendation_logs]
        A6[Pending/rejected listings hidden; approved and legacy unverified shown]
        A7[Imported ratings labelled initial scores]
        A8[Destination page shows nearby homestays using linked destination data]
    end

    B1 --> A1
    B1 --> A2
    B2 --> A3
    B2 --> A4
    B2 --> A5
    B4 --> A8
    B3 --> A7
    B5 --> A6
```

### Visual: owner flow — current vs planned

```mermaid
flowchart LR
    subgraph Current["Current state (not finished)"]
        C1[Owner registers with owner role] --> C2[Login]
        C2 --> C3[Owner dashboard]
        C3 --> C4[/owner/add mock form/]
        C4 --> C5[Saved only in browser memory<br/>random stock photo<br/>no admin approval]
    end

    subgraph Planned["Planned Day 11–14"]
        P1[Owner registers / logs in] --> P2[Structured homestay onboarding form<br/>details, address, type, photos]
        P2 --> P3[Photo upload API saves to Cloudinary<br/>and homestay_images]
        P3 --> P4[Listing saved as pending]
        P4 --> P5[Admin reviews queue]
        P5 -->|Approve| P6[Listing published and discoverable<br/>near its destination]
        P5 -->|Reject| P7[Owner sees rejection reason<br/>and can fix resubmit]
    end

    C5 -.->|replace with real flow| P1
```

### Changes made on Day 3

| File | Action | What it does |
|---|---|---|
| `docs/ghumantey/audit/D3_DATA_QA_REPORT.md` | Added | Plain report of destination/homestay checks, duplicate details, rating provenance, fixes applied, and remaining content gaps. |
| `backend/scripts/data_qa.py` | Added | Re-runnable QA script that checks duplicates, image gaps, tags/categories/activities, coordinates, and rating provenance. With `--apply-fixes`, quarantines the duplicate homestay and links active homestays to the nearest destination within 50 km. |
| `backend/scripts/seed_homestay_images.py` | Added | Uploads real owner-provided cover/gallery photos through the storage service from a JSON manifest and saves rows in `homestay_images`. It refuses to run unless real files exist; it does not create placeholder images. |
| `backend/app/core/config.py` | Changed | Added Cloudinary settings (`CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`, folder) and configurable upload size (default 5 MB), plus safe helper properties. |
| `backend/.env.example` | Changed | Added empty Cloudinary placeholders and upload-size setting for local setup. No real secrets are stored in the repository. |
| `backend/requirements.txt`, `backend/requirements-ci.txt` | Changed | Added the Cloudinary Python SDK so local and CI installs can import the upload service. |
| `backend/app/services/storage_service.py` | Added | Validates uploaded bytes by actual JPG/PNG/WEBP signature and maximum size, configures Cloudinary, uploads to the configured folder, and returns URL/public ID metadata. |
| `backend/app/api/uploads.py` | Added | New protected `POST /uploads/images` endpoint for owners/admins. Returns a clear error for wrong role, bad type, oversized file, or missing Cloudinary setup. |
| `backend/app/main.py` | Changed | Registered the new uploads router. |
| `backend/app/models/homestay.py` | Changed | Added destination link, business type, verification status/reason/verifier/time, active flag, timestamps, and image relationship + cover-image fallback property. |
| `backend/app/models/homestay_image.py` | Added | New `homestay_images` table model for cover/gallery photos with sort order, Cloudinary public ID, and uploaded time. |
| `backend/app/models/inquiry.py` | Added | New `inquiries` table model for traveller/owner trip enquiries and status/reply tracking. |
| `backend/app/models/saved_trip.py` | Added | New `saved_trips` and `trip_items` models so Day 6 can save real trip plans in the database instead of only the browser. |
| `backend/app/models/recommendation_log.py` | Added | New `recommendation_logs` model to record AI queries, preferences, returned destination IDs, latency, and feedback. |
| `backend/app/models/__init__.py` | Changed | Registered the new models so Alembic and tests see every table. |
| `backend/app/schemas/homestay.py` | Changed | Public homestay responses now include destination link, verification status, active flag, cover image URL, and image gallery list. |
| `backend/app/services/homestay_service.py` | Changed | Public homestay queries now hide inactive/pending/rejected rows, load images, and add destination-based discovery: linked stays first, then same-district stays. |
| `backend/app/api/homestay.py` | Changed | All public homestay endpoints use active/visible filtering and return image data. Added `GET /homestays/destination/{destination_id}` for nearby stays. |
| `backend/migrations/versions/d3a1f4c2b9e0_mvp_day3_schema.py` | Added | Alembic migration adding homestay verification/owner fields and the five new tables (`homestay_images`, `inquiries`, `saved_trips`, `trip_items`, `recommendation_logs`) with indexes and rollback support. Marks existing imported homestays as `unverified` rather than falsely approved. |
| `backend/tests/test_migrations.py` | Changed | Now verifies the new tables and homestay columns exist after upgrade and that full downgrade removes them. |
| `backend/tests/test_uploads.py` | Added | Tests format detection/validation, traveller rejection, successful owner upload with mocked storage, bad type/size rejection, and missing-configuration error. |
| `backend/tests/test_homestays.py` | Added | Tests destination-based ordering, cover/gallery data, and hiding rejected/pending stays while keeping approved and legacy unverified stays visible. |
| `src/components/shared/StarRating.jsx` | Changed | Supports a label instead of a review count so imported scores do not look like verified traveller review counts. |
| `src/components/cards/DestinationCard.jsx`, `src/components/cards/HomestayCard.jsx` | Changed | Rating shown as “initial score”; homestay card uses the new cover/gallery image fields from the API. |
| `src/pages/public/DestinationDetails.jsx` | Changed | Shows “Initial rating / Imported score” and explains that the star score is imported while GhumAntey user reviews are listed separately. Loads nearby homestays from the destination API. |
| `src/pages/public/HomestayDetails.jsx` | Changed | Shows cover plus gallery thumbnails when present, and labels the displayed rating as an imported initial score. |
| `src/pages/public/Home.jsx` | Changed | Replaced the claim “Every homestay is reviewed by real travelers” with honest wording about local stays and owner-managed listings being rolled out with verification. |
| `src/pages/traveler/TravelerDashboard.jsx` | Changed | Recommended destination score is also labelled as initial. |

No files were removed on Day 3.

### Database safety and Neon changes

1. Took a fresh ignored backup before any schema change:
   `backups/neon_pre_day3_20261224_185357.sql` (~1.0 MB, 14 tables).
2. Restored that backup into a temporary local PostgreSQL database,
   `tripai_day3_rehearsal`, verified all data, stamped the baseline revision, upgraded to
   `d3a1f4c2b9e0`, checked counts/tables, and downgraded back to baseline successfully.
3. On Neon, verified the 14 baseline tables matched, stamped `b11b5cb7fff1`, then ran
   `alembic upgrade head`. No baseline `upgrade` was run directly against Neon.
4. Ran the QA script with fixes: quarantined `GDK031` and linked 272 active homestays to their
   nearest destination (within 50 km).
5. Final Neon state verified: revision `d3a1f4c2b9e0 (head)`, 20 tables, 1,723 destinations,
   273 homestays (272 active, 1 quarantined rejected), 272 linked to destinations, 10 users,
   6 bookings, 4 reviews, 306 destination images.

### Verification results on Day 3

- Backend tests: **19 passed**.
- Frontend production build: passed (`vite build`, about 3 seconds; existing bundle-size warning only).
- Migration tests: fresh SQLite upgrade to head and downgrade to base passed; PostgreSQL restore
  rehearsal upgrade/downgrade passed; Neon upgrade applied and final state checked.
- Live API checks after restarting backend:
  - `/health` → 200, database ok.
  - `/homestays/destination/266?limit=2` → returned nearby homestays with new fields.
  - `/homestays/GDK031` → 404 (quarantined duplicate hidden).
  - `POST /uploads/images` bad type → 415; valid type without Cloudinary credentials → 503 with
    clear setup message.
- `git diff --check` passed; no secrets added.

### What is still not done or blocked after Day 3

- **Owner onboarding form and real listing creation (scheduled Day 11–14, not built on Day 3):**
  registering as an owner only creates the account; it does not yet open a homestay form. The
  existing `/owner/add` page is a leftover browser-only mock that uses a random stock image and
  does not save to the backend or go through admin approval. Day 3 only prepared the backend
  foundation for the real flow: verification fields, `homestay_images`, the Cloudinary upload
  API, pending/rejected visibility rules, and destination-linked discovery. The real structured
  form + API is D11-01, verification status is D11-02, admin approval is D12-01, owner CRUD is
  D14-01, and the real Add/Edit homestay UI with photo upload is D14-02.
- **D3-02 pilot homestay photos:** waiting for the user to provide real owner-approved photos for
  5–10 pilot homestays and add Cloudinary credentials to `backend/.env`. Once available, run the
  seed script and approve the listings. Until then, homestay cards keep the clean placeholder.
- **Destination photos:** 1,421 destinations still have no image; existing placeholder stays.
- **Legacy homestays:** 260 ownerless imported records are readable as `unverified` legacy rows;
  owners can claim/update them during onboarding (Day 11–15). No fake stories/photos were added.
- **Ratings:** imported baseline scores remain until real GhumAntey reviews replace them; UI now
  labels them honestly as initial/imported scores.
- **GitHub push:** still blocked by the saved token lacking `workflow` scope for
  `.github/workflows/ci.yml`. Commit remains local on `mvp/20-day-build` until the token is
  fixed or the user pushes through GitHub Desktop/SSH.

---

## Day 4 — Local Natural-Language Trip Planner, Fallback, Logging, and Evaluation

### In simple words

Day 4 made travel search work without the local MacBook AI service or Cloudflare tunnel. We
added a new backend endpoint, `POST /ai/planner`, that reads a traveller's plain-language query
and extracts budget, trip length, travel style, region, activities, and month/season using
simple rules and the real destination database. It then filters and ranks destinations, returns
a clear reason for each recommendation, and gives helpful 200 responses for empty, unclear, or
impossible queries instead of crashing with a 500.

Every planner request is stored in the existing `recommendation_logs` table with the query,
extracted preferences, returned destination IDs, model version, response type, latency, and
optional logged-in user ID. Guest requests are allowed and logged without a user ID.

The old `POST /ai/query` endpoint used by the existing page now tries the optional external AI
service first and always falls back to the same local planner if the service is not configured,
is unreachable, times out, or returns invalid JSON. The fallback response keeps the old response
shape (`results`, `nlp`, `final_score`) so the current frontend keeps working; it also marks
`fallback_used: true`.

Finally, we created a human-reviewed 25-query evaluation set and a repeatable evaluation script.
The baseline planner achieved **0.8800 mean Precision@5**, **0.8897 mean NDCG@5**, **100% hit
rate at 5**, and a **240.85 ms median latency** (337.92 ms mean against the remote Neon
database). Known weak spots are written down in the evaluation report. No database migration was
needed because `recommendation_logs` already existed from Day 3.

### Task checklist

| Task | What it covers | Status | How it was checked |
|---|---|---|---|
| D4-01 | Build `POST /ai/planner` with preference extraction (budget, duration, style, region, activities, month) | Done | Added `backend/app/schemas/planner.py`, `backend/app/services/planner_service.py`, and the endpoint in `backend/app/api/ai.py`. Ten sample queries in `backend/tests/test_planner.py` verify extracted preferences and ranked destination results, including image and reason fields. |
| D4-02 | Reliable local recommendation fallback with graceful ambiguity handling | Done | `/ai/query` tries the optional external service first, then falls back to the local planner on unconfigured/unavailable/timeout/invalid-JSON responses while returning legacy-compatible fields. Empty queries, unknown queries, and too-strict filters return HTTP 200 with helpful messages (`empty_query`, `popular_fallback`, `no_matches`). Tests simulate missing and unreachable AI service configuration with no external network dependency. |
| D4-03 | Log query, preferences, result IDs, model version, and latency for every planner request | Done | Every `/ai/planner` and `/ai/query` fallback call writes a `recommendation_logs` row through `log_planner_request`. Tests check query text, preferences, destination IDs, model version `ghumantey-local-planner-v1`, response type, latency, guest `user_id = null`, and logged-in `user_id` attachment when a valid Bearer token is sent. Logging failures are caught so they never break the response. |
| D4-04 | Create a 20–30 query human-reviewed evaluation set; record baseline Precision@5, NDCG@5, latency | Done | Added 25 reviewed queries with graded destination judgments in `docs/ghumantey/evaluation/D4_planner_eval_queries.json`, evaluation script `backend/scripts/evaluate_planner.py`, machine-readable results, and `docs/ghumantey/audit/D4_PLANNER_EVAL_REPORT.md` with metrics, per-query results, and known limitations. |

### Visual summary of Day 4 changes

```mermaid
flowchart LR
    subgraph Before["Before Day 4"]
        B1[Guest query went to /ai/query]
        B2[Needed MacBook AI service and Cloudflare tunnel]
        B3[Tunnel down, timeout, or bad JSON caused an error]
        B4[No structured preference extraction or local ranking]
        B5[No evaluation set or baseline metrics]
    end

    subgraph After["After Day 4"]
        A1[New POST /ai/planner runs inside backend]
        A2[Rule-based prefs: budget, days, style, region, activities, month]
        A3[Hard filters: budget, duration, region]
        A4[Soft scoring: style, activities, season, quality, query words]
        A5[Graceful 200 messages: empty_query, popular_fallback, no_matches]
        A6[Every request logged to recommendation_logs]
        A7[Old /ai/query uses external service first, then local fallback]
        A8[25-query human-reviewed evaluation with P@5, NDCG@5, latency]
    end

    B1 --> A1
    B2 --> A7
    B3 --> A5
    B4 --> A2
    B4 --> A4
    B5 --> A8
    A2 --> A3
    A3 --> A4
    A4 --> A5
    A4 --> A6
```

### Visual: request flow after Day 4

```mermaid
flowchart TD
    U[Guest or logged-in traveller] -->|POST /ai/planner| P[Local planner service]
    P --> E[Extract preferences from query]
    E --> F[Load destinations from database]
    F --> G{Hard filters:<br/>budget, duration, region}
    G -->|0 matches| N[HTTP 200 no_matches<br/>with helpful suggestions]
    G -->|matches| S[Score quality, style, activities,<br/>season, query words]
    S --> R{Any preferences found?}
    R -->|No| PF[HTTP 200 popular_fallback<br/>popular destinations]
    R -->|Yes| REC[HTTP 200 recommendation<br/>ranked top_k results + reasons]
    N --> L[(recommendation_logs)]
    PF --> L
    REC --> L

    U -->|POST /ai/query| Q[Legacy AI query]
    Q -->|AI_SERVICE_URL + TOKEN set| X[Try external AI service]
    X -->|Healthy JSON| OLD[Return external response]
    X -->|Unconfigured, unreachable,<br/>timeout, or invalid JSON| FB[Local planner fallback<br/>legacy-shaped response + fallback_used=true]
    FB --> L
```

### Evaluation summary (D4-04)

| Metric | Baseline result |
|---|---:|
| Human-reviewed queries | 25 |
| Mean Precision@5 | 0.8800 |
| Mean NDCG@5 | 0.8897 |
| Hit rate @5 | 1.0000 |
| Top-1 relevant | 1.0000 |
| Mean results returned | 4.84 |
| Latency mean / median / p95 | 337.92 ms / 240.85 ms / 494.60 ms |
| Latency max (first query, remote DB warm-up) | 1,862.05 ms |
| Response types | 25 `recommendation` |

Important honest notes from the report:

- Precision@5 uses a denominator of 5, so D4-Q22 (only one destination fits all hard filters)
  scores 0.20 even though returning that single result is correct; its NDCG@5 is 1.00.
- D4-Q02 ("Best heritage walk in Bhaktapur for a day") scored 0.20: "for a day" was not
  parsed as 1-day duration and "heritage walk" was not extracted as an activity, so generated
  Bhaktapur rows outranked heritage sites.
- D4-Q09 ("Monsoon waterfall trip in July under 5000") returned the two judged waterfalls first
  (NDCG@5 1.00) but then three unrelated destinations because waterfall was not a hard activity
  filter and month is a soft preference (P@5 0.40).
- "Annapurna region" is not a stored region value, so D4-Q19 matches by style/activity instead
  of a hard region filter.
- Latency includes reads from the remote Neon database during local development; it is not a
  production benchmark or load test.

### Changes made on Day 4

| File | Action | What it does |
|---|---|---|
| `backend/app/schemas/planner.py` | Added | Request/response schemas for `POST /ai/planner`, including optional `top_k` (1–20), extracted preference fields, destination result fields, score, reasons, and latency. |
| `backend/app/services/planner_service.py` | Added | Local deterministic planner: dictionary/pattern extraction for budget, duration, styles, region aliases, activities, month/season, and leftover keywords; hard budget/duration/region filters; soft scoring for style, activities, season, quality, and lexical matches; reason strings; image lookup; graceful empty/unknown/no-match responses; and safe `recommendation_logs` persistence. |
| `backend/app/api/ai.py` | Changed | Added `POST /ai/planner` with optional guest/Bearer logging, added `_optional_user_id` and `_planner_log`, and changed `POST /ai/query` to try the optional external service first and fall back to the local planner with a legacy-compatible response shape. Sentiment endpoint left unchanged. |
| `backend/tests/test_planner.py` | Added | 19 tests covering ten sample natural-language queries, every preference field, image/reason output, "May" month disambiguation, empty/unknown/no-match 200 responses, no external AI configuration dependency, request logging fields and latency, guest vs logged-in user logging, and legacy `/ai/query` fallback for unconfigured and unreachable AI service. |
| `backend/scripts/evaluate_planner.py` | Added | Re-runnable evaluation script that loads the human-reviewed JSON, calls `plan_trip`, computes P@5, NDCG@5, hit/top-1 rates, and latency stats, prints a table, and can save JSON results. |
| `docs/ghumantey/evaluation/D4_planner_eval_queries.json` | Added | 25 realistic Nepal travel queries with human-reviewed destination ID grades (2/1) and notes, reviewed against real destination records. |
| `docs/ghumantey/evaluation/D4_planner_eval_results.json` | Added | Full machine-readable output from the final evaluation run: per-query preferences, returned IDs, grades, P@5, NDCG@5, and latency. |
| `docs/ghumantey/audit/D4_PLANNER_EVAL_REPORT.md` | Added | Plain-language evaluation report with methodology, baseline metrics, full per-query table, known limitations, and honest interpretation. |
| `docs/ghumantey/ghumantey-workflow.md` | Changed | Added this Day 4 summary, task checklist, before/after and request-flow diagrams, files list, verification results, and remaining gaps; updated current status and later-days running list. |
| `README.md` | Changed | Updated architecture, AI recommendation, deployment, troubleshooting, limitations, and future-enhancement wording so it no longer says the only way to get recommendations is the MacBook tunnel; documents the local planner and optional external AI service. |

No files were removed on Day 4. No database migration or Neon schema change was made because
`recommendation_logs` already existed from Day 3.

### Verification results on Day 4

- Backend tests: **38 passed** (19 existing + 19 new planner/fallback tests).
- Planner evaluation script: 25 queries evaluated; mean Precision@5 **0.8800**, mean NDCG@5
  **0.8897**, hit rate **1.0000**, mean latency **337.92 ms**, median **240.85 ms**.
- Frontend production build: passed (`vite build`, existing bundle-size warning only).
- `git diff --check`: passed; no secrets or database URLs added to the repository.
- No live Neon writes were made by the evaluation script; planner logging is verified in the
  isolated SQLite test database.

### What is still not done or blocked after Day 4

- **Unified AI Planner page (D5-01, next day):** `POST /ai/planner` is ready, but the new
  guest-accessible planner page with natural-language input and example prompts is Day 5 work.
  The existing page still calls `POST /ai/query` (now backed by local fallback).
- **Mock `TripAIAssistant` component:** kept installed until Day 5 as planned and not mounted at
  `/ai-assistant`.
- **Planner limitations:** rule-based parsing misses some phrasing/synonyms (for example "for a
  day", "heritage walk", and "Annapurna region" as a hard region), and soft activity matching can
  add weak results in top 5. See the evaluation report for the detailed list.
- **Default destination budget/duration data:** some imported/generated rows have odd values or
  name/category mismatches (for example the 1-day "Annapurna Base Camp (ABC)" duplicate), which
  can affect ranking quality. Further data cleanup remains a later data task.
- **External AI service:** still optional and not deployed (the repo's heavy local AI service is
  not on Render). Day 4 no longer depends on it for guest recommendations, and AWS AI/ML remains
  deferred as agreed.
- **D3-02 pilot homestay photos and GitHub push:** still blocked as listed under Day 3; no
  change on Day 4.

---

## Day 5 — Unified Guest AI Planner Page, Result Cards, States, and Route Consolidation

### In simple words

Day 5 turned the backend planner from Day 4 into the visible travel-planning experience. A
visitor can now open `/planner` without an account, type a trip in plain language (or click an
example prompt), and see real ranked destination cards from the local planner. Each card shows
an image, rating, budget, trip length, best season, match reasons, activities, feedback buttons,
a link to view the destination, a link to the browser day-by-day draft, and an Add to Trip
button. Guests can give feedback and explore; Add to Trip asks them to log in first. Logged-in
travellers can save a destination into a draft `My Nepal trip`.

We also replaced the old split experience: `/ai-assistant` and `/recommendations` now redirect
to `/planner` while keeping the query string, the navigation has one `Trip Planner` link, and
the old mock chat and obsolete recommendation files were deleted. Every state has a visible
screen (loading skeleton, error with retry, offline banner, empty initial state, no matches, and
popular fallback), and the page was checked at desktop width and 375px mobile width.

### Task checklist

| Task | What it covers | Status | How it was checked |
|---|---|---|---|
| D5-01 | Build unified AI Planner page (guest accessible) with NL input and example prompts | Done | New public `/planner` route and `Planner.jsx`; clicking an example fills the textarea; guest query returned real ranked cards without login; desktop and 375px layouts verified. |
| D5-02 | Build recommendation result cards with reason, image, budget, rating, add-to-trip and feedback | Done (with Day 6 bridge note) | Cards show image, rating, budget, duration/season, reasons, activities, details/draft links, feedback, and Add to Trip. Feedback persists on `recommendation_logs.feedback`; logged-in Add to Trip persists a draft trip and item without duplicates. Because full saved-trip CRUD is D6-01, Day 5 added a minimal `POST /ai/planner/add-to-trip` bridge that creates/reuses a draft titled `My Nepal trip`. |
| D5-03 | Add planner loading, error, empty and offline states with mobile responsiveness | Done | Verified loading skeleton, empty-query alert, no-match suggestions, popular fallback, offline banner + offline submit error, backend-down connection error + successful retry, and 375px mobile without horizontal overflow. |
| D5-04 | Consolidate `/ai-assistant` and `/recommendations` into single Planner route; remove mock chat | Done | Both old routes redirect to `/planner` and preserve `?q=`; Navbar/Footer/Home/Dashboard point to `/planner`; mock chat and obsolete recommendation files deleted. |

### Visual summary of Day 5 changes

```mermaid
flowchart LR
    subgraph Before["Before Day 5"]
        B1[Guest or traveller] --> B2[/ai-assistant page<br/>old AI query flow]
        B1 --> B3[/recommendations page<br/>old preference form]
        B1 --> B4[Mock chat widget<br/>kept on disk]
        B5[Nav had multiple planner-style entry points]
    end

    subgraph After["After Day 5"]
        A1[Guest or logged-in traveller] --> A2[/planner<br/>single public page]
        A2 --> A3[POST /ai/planner<br/>ranked destination cards]
        A3 --> A4[Feedback<br/>recommendation_logs.feedback]
        A3 --> A5[Add to Trip<br/>logged-in only -> draft SavedTrip]
        A2 --> A6[Open day-by-day draft<br/>-> /trip-plan]
        A7[/ai-assistant and /recommendations/] -->|redirect, keep query| A2
        A8[Navbar: one Trip Planner link] --> A2
        A9[Mock chat and old recommendation files] -->|deleted| X[Removed]
    end
```

### Visual: planner user and request flow after Day 5

```mermaid
sequenceDiagram
    actor Guest
    actor Traveller
    participant UI as /planner React page
    participant API as FastAPI /ai/planner*
    participant DB as Neon PostgreSQL
    Guest->>UI: submit plain-language query
    UI->>API: POST /ai/planner (query, top_k=6)
    API->>DB: read destinations + insert recommendation_logs
    API-->>UI: results, preferences, log_id
    UI-->>Guest: ranked cards with image, rating, budget, reasons, activities
    Guest->>UI: click Yes or No feedback
    UI->>API: POST /ai/planner/feedback (log_id, feedback)
    API->>DB: update recommendation_logs.feedback after ownership check
    API-->>UI: 200 saved (or 403 for another user's log)
    Traveller->>UI: click Add to trip
    UI->>API: POST /ai/planner/add-to-trip (destination_id + Bearer token)
    API->>DB: find/create draft SavedTrip "My Nepal trip" + add TripItem if new
    API-->>UI: added true/false, item_count
    UI-->>Traveller: In your trip / duplicate message
    Guest->>UI: click Log in to add
    UI-->>Guest: redirect to /login with toast
```

### Visual: planner page states (D5-03)

```mermaid
stateDiagram-v2
    [*] --> Empty
    Empty --> Loading: submit valid query
    Loading --> Results: 200 with matches
    Loading --> NoMatches: 200 no_matches
    Loading --> PopularPicks: 200 popular_fallback
    Loading --> Error: server unreachable / offline
    Error --> Loading: Try again
    Results --> OfflineBanner: browser goes offline
    OfflineBanner --> Loading: after reconnect, Try again
    OfflineBanner --> Error: submit while offline
    Results --> Loading: submit a new query
```

### Changes made on Day 5

#### Backend

| File | Action | What it does |
|---|---|---|
| `backend/app/schemas/planner.py` | Changed | Adds `log_id` to planner responses and adds schemas for planner feedback and the minimal Add to Trip bridge (`PlannerFeedbackRequest/Response`, `PlannerAddToTripRequest/Response`). |
| `backend/app/api/ai.py` | Changed | `POST /ai/planner` now returns the saved log ID; added `POST /ai/planner/feedback` (validates feedback, checks ownership for user-linked logs, allows guest logs) and `POST /ai/planner/add-to-trip` (login required, validates destination, creates/reuses the user's draft `My Nepal trip`, avoids duplicate items). Legacy `/ai/query` fallback also includes `log_id`. |
| `backend/tests/test_day5_planner_actions.py` | Added | 6 isolated tests covering feedback persistence/validation/ownership and Add to Trip auth, destination validation, duplicate prevention, and user isolation. |

#### Frontend

| File | Action | What it does |
|---|---|---|
| `src/pages/public/Planner.jsx` | Added | New public `/planner` page: plain-language textarea, clickable example prompts, URL/session restore, real result cards with required fields, feedback, Add to Trip login handling, day-plan draft link, loading skeleton, error/retry, offline banner, empty and no-match/popular states, and responsive layout. |
| `src/App.jsx` | Changed | Added public `/planner` route; old `/ai-assistant` and `/recommendations` now redirect to `/planner` through `LegacyPlannerRedirect`, preserving query strings; removed old page imports/protected route. |
| `src/components/layout/Navbar.jsx` | Changed | Replaced planner/assistant links with one `Trip Planner` link to `/planner`. |
| `src/components/layout/Footer.jsx` | Changed | Footer `Trip Planner` link now points to `/planner`. |
| `src/pages/public/Home.jsx` | Changed | Home search and CTA now navigate to `/planner`. |
| `src/pages/traveler/TravelerDashboard.jsx` | Changed | Dashboard planner CTA now navigates to `/planner`. |
| `src/pages/traveler/TripPlan.jsx` | Changed | Back/navigation links return to `/planner` and use `restorePlanner` state so the previous results can be restored. |
| `src/layouts/TravelerLayout.jsx` | Changed | Removed the stale commented `/recommendations` sidebar link and its unused icon import. |

#### Removed frontend files

| File | Action | Why it was safe to remove |
|---|---|---|
| `src/pages/public/AIAssistant.jsx` | Removed | Old assistant page replaced by `/planner`; old route now redirects. |
| `src/pages/traveler/TripAIAssistant.jsx` | Removed | Mock chat widget retired on Day 5 as planned; not mounted anywhere. |
| `src/pages/traveler/RecommendationForm.jsx` | Removed | Obsolete preference form page replaced by the unified planner. |
| `src/components/cards/RecommendationCard.jsx` | Removed | Only used by the removed old recommendation pages; new Planner card is in `Planner.jsx`. |
| `src/data/recommendations.js` | Removed | Old static mock recommendation data used only by removed files. |

#### Documentation

| File | Action | What it does |
|---|---|---|
| `docs/ghumantey/ghumantey-workflow.md` | Changed | Added this Day 5 summary, checklist, before/after and request/state diagrams, files list, verification results, and honest limitations; updated current status and running list. |
| `README.md` | Changed | Added Day 5 planner update, documented `/planner`, legacy redirects, feedback and minimal Add to Trip endpoints, updated test steps and limitations. |

No database migration or Neon schema change was needed because `recommendation_logs`,
`saved_trips`, and `trip_items` already existed from Day 3.

### Verification results on Day 5

- Backend tests: **44 passed** (19 existing + 19 Day 4 + 6 new Day 5 tests); only existing
  dependency deprecation warnings.
- Frontend production build: passed (`vite build`, 1300 modules, existing chunk-size warning
  only).
- Live local browser verification against the local backend and real Neon data:
  - **Guest D5-01/D5-02:** opened `/planner`, clicked the Chitwan example (filled the box),
    submitted as a guest, and got one real ranked card for `Chitwan National Park` with image
    `/destination-images/img5.jpg`, rating 4.7, NPR 8,000 budget, 3 days, Oct-Mar, match
    reasons, and activities; no console errors on success.
  - **Feedback:** guest `Yes` saved `recommendation_logs.feedback = 'helpful'` for the planner
    log (`log_id` 6) and showed `Feedback saved`; database row confirmed.
  - **Guest Add to Trip:** clicking `Log in to add` redirected to `/login` with the toast
    “Log in to save this destination to your trip.”
  - **D5-04 redirects:** `/ai-assistant?q=...` and `/recommendations?q=...` both redirected to
    `/planner?q=...`, kept the query string, and rendered results; Navbar showed one
    `Trip Planner` link.
  - **D5-03 states:** loading skeleton observed while a request was in flight; empty query
    showed a clear alert; strict low-budget query showed `No exact matches` with suggestions;
    gibberish query showed `Popular picks` with 6 destinations; offline simulation showed the
    offline banner and a retryable connection error; stopping the backend showed the connection
    error and clicking `Try again` after restart returned 6 results.
  - **Mobile/desktop:** at 375×812 there was no horizontal overflow (`scrollWidth` 375,
    `scrollHeight` 3219, card width 343px), image/rating/actions were present, and console
    errors were empty; desktop was visually checked and full-page screenshot reviewed.
  - **Logged-in Add to Trip (temporary QA user):** login through the UI worked; Add to Trip
    returned 201 with `trip_id` 2, `added: true`, `item_count: 1`; database had one draft
    `saved_trips` row (`My Nepal trip`) and one `trip_items` row for destination 5. Clicking
    again after reload returned `added: false`, `item_count: 1`, with
    “Chitwan National Park is already in your trip.” and no duplicate item.
  - **Feedback ownership and auth:** user-linked planner log accepted feedback from its owner
    (200), rejected guest feedback (403) and another logged-in user's feedback (403); guest
    Add to Trip returned 401 without a token.
  - **QA cleanup:** both temporary QA users and all QA-created rows (2 users, 1 saved trip,
    1 trip item, and 10 QA logs — 9 guest logs plus the user log) were deleted afterward,
    restoring baseline counts: 10 users, 1 saved trip, 1 trip item, logs 1–4. No schema or
    migration change was made.
- `git diff --check`: passed.

### What is still not done or blocked after Day 5

- **Full saved-trip CRUD and My Trips (Day 6, D6-01):** Day 5's Add to Trip is intentionally a
  minimal bridge because D5-02 depends on D6-01. It always uses the single draft title
  `My Nepal trip`, creates a `SavedTrip` if missing, and adds one `TripItem` per destination.
  There is still no My Trips page, trip picker/rename/delete, multiple trip support, day split,
  or printable/shareable plan UI.
- **Feedback scope:** `recommendation_logs.feedback` stores one value per planner request log,
  not one value per destination card. After a traveller clicks Yes/No, all cards in that
  result set show the saved state; the backend has no per-destination feedback table yet.
- **Offline behaviour note:** the offline banner keeps current results visible until a new
  search is attempted. Submitting while offline shows a retryable connection error instead of
  silently failing or showing a blank page.
- **Planner quality limits:** the Day 4 rule-based parsing/ranking limitations remain
  unchanged (for example “for a day”, “heritage walk”, “Annapurna region” as a hard region, and
  soft activity matches). The D4 evaluation report still applies.
- **External AI service:** still optional, undeployed, and not required for the planner; AWS
  AI/ML remains deferred.
- **D3-02 pilot homestay photos and GitHub push:** still blocked as listed under Day 3. No
  push was made on Day 5.

---

## Running List of Known Items for Later Days

These were found during the baseline audit and are scheduled for their roadmap days. They are not
hidden: they are still present on Day 1.

- Day 3 pending finish: upload real owner-approved photos for 5–10 pilot homestays and add
  Cloudinary credentials (D3-02). The upload service, seed script, QA report, and MVP schema
  migration are done.
- Day 5 (completed): unified guest-accessible `/planner` page, example prompts, result cards
  with feedback and minimal Add to Trip, states/mobile responsiveness, legacy route redirects,
  and removal of the mock chat/obsolete recommendation files. See the Day 5 section above.
- Day 6: replace the browser-only trip plan draft with full `saved_trips` / `trip_items`
  database CRUD, expand the Day 5 minimal Add to Trip draft bridge (`My Nepal trip`), add My
  Trips, multiple destinations, day split + budget, and printable/shareable plan.
- Day 7–9: destination detail polish, homestay discovery filters/pagination, enquiry flow.
- Day 10–15: traveler area, owner onboarding/admin approval, real owner dashboard, homestay
  reviews.
- Day 16–20: security pass, pilot content, accessibility/UX audit, staging deployment,
  monitoring, launch gate.

---

## How Future Days Will Be Recorded

For each new day, add a section above with:

1. **Day number and simple summary** — what we tried to achieve in plain words.
2. **Task checklist** — task ID, status, and how it was checked.
3. **Visual summary** — a simple Mermaid or ASCII diagram showing before/after, data flow, or
   user flow so the change is easier to understand at a glance.
4. **Files added / changed / removed** — path, action, and reason in simple language.
5. **Commands run and results** — what passed or failed.
6. **What is still not done or broken** — so nothing gets forgotten.
