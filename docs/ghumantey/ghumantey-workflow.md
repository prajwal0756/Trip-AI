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
  and Day 3 (D3-01, D3-03, D3-04; D3-02 partially prepared and waiting for real owner photos
  plus Cloudinary credentials)
- **Next:** Day 4 — natural-language trip planner endpoint with preference extraction
- **Git note:** Day 1 commit `7142f79` is saved locally on `mvp/20-day-build`. GitHub rejected
  the branch push because the saved token lacks the `workflow` scope needed to upload the CI
  file. The user will push later; development continues locally.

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

## Running List of Known Items for Later Days

These were found during the baseline audit and are scheduled for their roadmap days. They are not
hidden: they are still present on Day 1.

- Day 3 pending finish: upload real owner-approved photos for 5–10 pilot homestays and add
  Cloudinary credentials (D3-02). The upload service, seed script, QA report, and MVP schema
  migration are done.
- Day 4–5: replace offline-tunnel AI query with a planner that has a local fallback; extract
  preferences; evaluation set; replace mock assistant widget.
- Day 6: replace the browser-only trip plan draft with `saved_trips` / `trip_items` database
  persistence, My Trips, multiple destinations, day split + budget, and printable/shareable plan.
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
