# Ghumantey — Product Review, 20-Day MVP Roadmap & 6-Month Product Plan

> Prepared from:
> - `Ghumantey – Business Plan, Product Requirements & SaaS Development Roadmap.pdf` (45 pages, Nov 2026)
> - Current codebase audit of `Trip-AI` on 23 Dec 2026
>
> Companion Notion-ready databases are in `docs/ghumantey/notion_import/`.

---

## 1. Document Review — What the PDF Gets Right

The PDF is a strong founding-partner document. It clearly separates existing capabilities, items under development, and proposed future features, and it avoids pretending proposed features already exist.

### Strengths

1. **Audit-first strategy** — Phase 0 requires full inventory of the current repo, database, AI modules and roles before building anything new. We have now completed that audit for the current repo.
2. **Clear positioning** — "AI-powered travel discovery and tourism platform", not a generic booking site or chatbot.
3. **Nepal-first, B2C + B2B hybrid** — free traveller discovery builds audience; business subscriptions and measurable enquiries generate revenue.
4. **Correct monetisation order** — subscriptions first, booking commissions later. Advice to validate willingness-to-pay before building payment systems is sound.
5. **Trust principles** — paid placements must be disclosed and must never silently override organic AI ranking; recommendation quality must be measured on a human-reviewed evaluation set.
6. **SaaS fundamentals** — multi-tenancy, business-scoped authorisation, role checks on every endpoint, audit logs, server-side payment verification, tested backups.
7. **Pilot-first launch** — 5–10 accommodation providers, 1–3 agencies, 20–50 traveller testers; quiet pilot before broad marketing.
8. **Honest financials** — prices and revenue scenarios are clearly labelled as hypotheses, not forecasts.
9. **Legal and operational awareness** — privacy policy, terms, listing permissions, company registration, Nepal-qualified legal review.

### Gaps / Risks in the Document

1. **Timeline mismatch** — the document's own roadmap is ~18 weeks to public beta. A 20-day MVP is possible only with a hard scope cut: no payments, no agency packages, no advanced multi-tenant team management.
2. **MVP scope needs adjustment** — the PDF lists reviews and saved trips as post-MVP, but the founder's explicit priority includes proper trip planning and traveller profiles. The 20-day plan includes a lean version of saved trips and reviews because they are core to traveller value.
3. **No concrete evaluation dataset or acceptance tests** — the PDF says to create them, which is correct, but doesn't include them. Day 4 and Day 16 of the roadmap create these.
4. **Repo gaps are larger than assumed** — many traveller and owner screens are mock/React-state only; owner registration role is broken; homestays have no photos; AI service depends on an offline Cloudflare tunnel. The PDF anticipated audit findings, and this plan addresses them.
5. **Document ends at Chapter 12** — the table of contents lists Chapters 13–15 and appendices (KPIs, 30-day plan, partner meeting agenda), but the attached 45-page file ends with the risk table. KPIs, milestones and risks have been created separately in the Notion databases.
6. **Market assumptions still unvalidated** — pricing (NPR 399 / 799 / 1,499 etc.) and demand are hypotheses; the plan schedules validation interviews before building billing.

### Verdict on the PDF

**8.5/10 as a strategy and requirements document.** It is thoughtful, ethical and technically aware. It needs to be translated into a tighter, measurable execution plan for the 20-day constraint — which is what the rest of this plan does.

---

## 2. Current Repo Audit — 23 Dec 2026

### What Works

- React 18 + Vite + Tailwind frontend with polished public visual design.
- FastAPI backend connected to Neon PostgreSQL.
- **1,723 destinations** in DB with images; listing, detail, search/filter and destination review submission work.
- JWT login/register, bcrypt passwords, role normalisation.
- **273 homestays** in DB; listing/search endpoints exist.
- Bookings and reviews APIs exist; reviews work on destination details.
- Home page loads real popular destinations and featured homestays.

### Critical Gaps to Fix in the 20 Days

| Area | Current State | MVP Action |
|---|---|---|
| Navbar | White links on cream background on non-home pages; mobile menu same issue | Fix contrast on every route |
| Branding | "TripAI" mixed with "GhumAntey" in title, footer, login/register, backend copy | Unify to GhumAntey |
| Owner registration | Role toggle ignored; backend creates every user as `user`; only 1 owner exists | Accept/validate `role`; test both roles |
| Demo login | Fake credentials fail with 401 | Remove or seed working demo accounts |
| Profiles | Profile edits local only; no PATCH API; theme toggle crashes (`setTheme` stub) | Persist profile; fix or remove theme selector |
| AI Planner | `/ai/query` tunnel offline; `/recommendations` only takes exact `destination_name`; unknown names cause 500; preference form controls mostly ignored | NL planner with local fallback, prefs extraction, logging, eval set |
| Trip planning | No saved trips, no day plan, no itinerary | Build lean saved trips + day plan + print view |
| Homestay photos | No `homestay_images` table; all show gradient placeholder | Storage + upload + 5–10 pilot homes with real photos |
| Homestay discovery | 6 per page, count wrong, sort only current page, no district/price/guest filters, no visible CTA, detail has no Book/Enquiry CTA | Server pagination/filter/sort + detail gallery + enquiry CTA |
| Booking/enquiry | Booking modal only reachable via `?book=ID`; owner inbox mock; owner cannot update others' bookings | Enquiry model/API + traveller modal/My Enquiries + owner inbox |
| Owner dashboard | Add/Edit/Delete only React state; lost on refresh; mock destinations; random Unsplash; `$` instead of NPR; broken summary cards | Real owner APIs/UI, owner_id scoping, upload, NPR, layout fix |
| Admin | No admin role/UI; no approval workflow; no audit logs | Admin role, business onboarding/verification queue, approve/reject + reason |
| Reviews | Traveler Reviews page local-only; no homestay reviews; fake-looking 5.0 (80) ratings | Homestay reviews API/table, wire page, realistic data |
| Favorites | Defaults to fake `['d1']`, `['h1']`, local only | Persist per user or remove from MVP |
| Deploy/QA | 266 MB images served raw; no migrations/tests/CI in repo; no monitoring; no legal pages | Optimise images, baseline Alembic/pytest, staging deploy, monitoring, legal pages |

---

## 3. MVP Definition (20 Days)

### One-sentence MVP

> Any visitor can describe a Nepal trip in plain language, get relevant destination recommendations with reasons, save a day-by-day trip, discover pilot homestays with real photos and send an enquiry; owners can register, get verified by an admin, manage real listings and reply to enquiries.

### In Scope (P0)

1. Guest AI Planner (no login) with natural-language preference extraction and local fallback.
2. Saved trips with day-by-day plan, budget estimate and printable view.
3. Destination browsing/detail polish, pagination/filter correctness, nearby homestays.
4. Homestay discovery with photos, filters, server sort/pagination, detail page and enquiry CTA.
5. Enquiry workflow: traveller sends, owner sees and updates status.
6. Auth with traveller/owner roles, working demo accounts, persisted profiles, admin seed.
7. Owner business onboarding + admin verification (pending/approved/rejected).
8. Owner real dashboard and homestay CRUD with image upload, owner isolation.
9. Real reviews for destinations and homestays with realistic seed data.
10. Security/QA, staging deploy, monitoring, legal pages, pilot onboarding, soft launch.

### Explicitly Out of Scope for MVP (Move to 6-Month Plan)

- Subscriptions, payments, eSewa/Khalti checkout.
- Agency package marketplace and lead pipeline.
- Full multi-tenant team memberships (`businesses`, `business_members`).
- Advanced drag/drop itinerary, maps routing, weather API, Nepali localisation.
- Native mobile apps / full offline PWA.
- White-label SaaS, international expansion.

### Team / Effort Assumption

The 20-day plan has **82 tasks (67 P0)** and assumes roughly full-time focus with AI-assisted coding. It is intentionally aggressive. If behind schedule, keep the launch gate below and drop P1 items first.

**Minimum launch gate if time slips:** working guest planner with fallback + saved trip + pilot homestay discovery/enquiry + owner onboarding/admin approve/listing + auth/profile + staging deploy + security basics. Reviews, favorites, moderation and password reset can be documented as known limitations if unavoidable.

---

## 4. 20-Day MVP Roadmap (Summary)

Full acceptance criteria are in `notion_import/02_MVP_20_Day_Tasks.csv`.

| Day | Epic | Focus | Key Deliverable |
|---:|---|---|---|
| 1 | E0 | Audit, baseline, env, backups, DB migrations, pytest/CI | Stable baseline; audit & MVP cut signed |
| 2 | E0/E1 | Navbar contrast, brand unify, role registration, demo accounts, profile API, theme fix | Auth/roles/profile working; no fake demo login |
| 3 | E2 | Destination data QA, image storage + upload service, pilot homestay photos, MVP schema migration | Schema + media pipeline ready; pilot homes have photos |
| 4 | E3 | NL planner endpoint, preference extraction, local fallback, query logging, eval set | Planner API works without tunnel; 10 queries pass; no 500s |
| 5 | E3 | Unified AI Planner UI, result cards with reasons/actions, loading/error states, route consolidation | Guest can query and explore results; mock chat gone |
| 6 | E4 | saved_trips/trip_items API, My Trips UI, day split + budget, print/share view | Trip survives refresh; day-by-day plan exportable |
| 7 | E5 | Destination detail contrast/fallback, nearby stays, map link, season/budget, pagination/count, save actions | Destination experience polished and accurate |
| 8 | E6 | Homestay listing count/sort/pagination, filters, card images/badge, detail gallery/map/CTA | Real homestay discovery with 273 records paginated correctly |
| 9 | E6 | Enquiry model/API, traveller modal + My Enquiries, owner inbox, E2E wire-up | Traveller enquiry appears in owner inbox |
| 10 | E1/E9 | Persist favorites, real traveler dashboard, wire traveler reviews, profile polish | Traveler area has no mock data |
| 11 | E7 | Owner onboarding form + API, verification status, admin role/guard, optional agency flag | Owner submits business; pending state visible |
| 12 | E7 | Admin pending queue approve/reject + audit, moderation, notification, authorization tests | Admin flow end-to-end; unauthorized blocked |
| 13 | E8 | Replace owner mock data, real dashboard stats, SummaryCard fix + NPR, owner profile persist | Owner dashboard reflects DB |
| 14 | E8 | Owner homestay CRUD + scoping, Add/Edit UI with image upload, availability, isolation tests | Owner manages own listings only |
| 15 | E9 | Homestay review API/UI + rating summary, review submit eligibility + sentiment fallback, honest copy, moderation | Reviews real and persistent |
| 16 | E10 | Security pass, password reset or documented deferral, audit logs, backup restore test, backend test suite | Critical pytest suite green in CI |
| 17 | E2/E10 | Onboard 5–10 pilot homestays, legal pages/favicon/SEO meta, image optimisation, clean seed data | Pilot content ready; no 19 MB hero images |
| 18 | E10 | Full UX desktop/mobile audit, accessibility, broken links/404/console errors, Lighthouse | Key flows usable at 375/768/1280; accessibility >= 90 |
| 19 | E10 | Staging deploy (Vercel + Render + Neon + storage + HTTPS), E2E smoke, eval report, monitoring/backups | Staging live; alerts fire; smoke tests pass |
| 20 | E10 | Production launch gate, pilot pack + feedback form, final backup/tag v0.1.0-mvp, soft launch to 20–50 testers | MVP launched with triage board active |

### Milestones

| Milestone | Day | Gate |
|---|---:|---|
| Baseline stabilised | 2 | CI green, setup <30 min, audit signed |
| AI Planner usable by guest | 5 | 10 sample queries pass, p95 <5s, no 500s |
| Trip saved & exportable | 6 | Trip CRUD persists, print/PDF works |
| Homestay discovery + enquiry live | 9 | Enquiry visible in owner inbox |
| Business onboarding + admin verification | 12 | Owner pending queue + approve/reject with audit row |
| Owner dashboard real + isolated | 14 | Cross-owner tests pass |
| Staging deployed | 19 | E2E smoke pass, monitoring alerts |
| MVP soft launch | 20 | 0 P0 bugs, 5–10 homestays, 20–50 tester signups |

---

## 5. Post-MVP 6-Month Roadmap (Summary)

Full 72 tasks with acceptance criteria and metrics are in `notion_import/03_Post_MVP_6_Month_Tasks.csv`.

| Month | Theme | Main Outcomes |
|---:|---|---|
| 1 | Pilot hardening & retention foundation | Bug burn-down, recommendation feedback loop, analytics/KPI dashboard, transactional email, multi-image galleries + CDN, destination data enrichment, better search, security lifecycle, owner UX research, performance, CI/CD hardening, review moderation/owner replies |
| 2 | Agency module & trip planner v2 | Agency onboarding/profile/verification, package CRUD + public directory/detail + enquiries, lead management v2, availability calendar, booking confirmation/cancellation policy, owner/admin analytics, itinerary drag/drop + maps + PDF, shareable trips, notification center, multi-tenancy hardening |
| 3 | Monetisation | Willingness-to-pay interviews, plans/subscriptions/entitlements schema + API, eSewa/Khalti research/sandbox, server-side payment verification, subscription checkout/billing, entitlement gates, trials/upgrades, admin billing, disclosed featured listings, pricing/legal/receipts, MRR/ARR dashboard, first paid cohort |
| 4 | Advanced planning, localisation & growth | Advanced itinerary builder, map routes/POIs, weather/best-season guidance, Nepali language switcher, multi-currency, programmatic SEO + schema.org, content hub/CMS, personalisation v1, review photos/replies/helpfulness, WCAG audit, performance/CDN tuning, referral/lifecycle campaigns |
| 5 | Scale, reliability & retention | PWA improvements, mobile app decision memo, recommendation engine v2 hybrid ranking, multi-turn conversational planner, eval regression suite, owner growth tools, disaster recovery/uptime SLOs, external penetration test, load testing, analytics warehouse/cohorts, support desk/KB, churn experiments |
| 6 | Expansion readiness & v1 | Verified destination coverage across all 7 provinces, white-label architecture readiness, international expansion research memo, localisation architecture, advanced owner forecasting, agency commission tracking (if validated), PWA push notifications, data governance/PII/export-delete, legal/ops pack finalisation, investor/partner report, 6-month retrospective, public v1 launch campaign |

---

## 6. Notion Database Setup

Notion is **not connected** to this workspace (no Notion integration/token available), so the databases below are import-ready CSV files. If you provide a Notion integration token and target parent page, they can be pushed via the Notion API in a follow-up.

### Import Steps (5 minutes)

1. In Notion, create a page called **Ghumantey — Product HQ**.
2. Import each CSV in `docs/ghumantey/notion_import/` into that page:
   - `01_Epics.csv` → database **Epics**
   - `02_MVP_20_Day_Tasks.csv` → database **MVP Tasks (20 Days)**
   - `03_Post_MVP_6_Month_Tasks.csv` → database **Post-MVP Tasks (6 Months)**
   - `04_Milestones.csv` → database **Milestones**
   - `05_KPIs.csv` → database **KPIs**
   - `06_Risks.csv` → database **Risks**
   - `07_PRD_vs_Current_Gap_Audit.csv` → database **PRD Gap Audit**
3. Add relations manually:
   - MVP Tasks `.Epic_ID` → Epics `.Epic_ID`
   - Post-MVP Tasks `.Epic_ID` → Epics `.Epic_ID`
   - Risks / KPIs optionally linked to relevant milestones.
4. Recommended views:
   - MVP Tasks: Board by `Day`, Table filtered `Priority = P0`, Calendar by `Day`.
   - Post-MVP Tasks: Board by `Month`, Timeline view by `Month`.
   - Risks: Board by `Impact`.
   - KPIs: Table grouped by `Phase`.
5. Set all `Status` properties to `Not Started`.

### Database Schema Summary

- **Epics**: Epic_ID, Epic_Name, Phase, Timeline, Goal, Success_Outcomes
- **MVP Tasks**: Task_ID, Task, Day, Week, Epic_ID, Priority, Size, Owner, Dependencies, Acceptance_Criteria, Status
- **Post-MVP Tasks**: Task_ID, Month, Week, Epic_ID, Task, Priority, Owner, Dependencies, Acceptance_Criteria, Metric_or_Outcome, Status
- **Milestones**: Milestone_ID, Milestone, When, Phase, Definition_of_Done, Gate_Metric
- **KPIs**: KPI_ID, KPI, Phase, Target, How_Measured, Cadence, Owner
- **Risks**: Risk_ID, Risk, Category, Impact, Likelihood, Mitigation, Owner
- **PRD Gap Audit**: PRD_Area, PRD_Requirement, Current_Repo_State_Dec_23_2026, MVP_Action, Priority

---

## 7. Immediate Next Step

Start Day 1 of the MVP roadmap:
1. Create audit/baseline doc and tag the current repo.
2. Add migrations, pytest scaffolding and CI.
3. Verify env/secrets, health endpoint, structured logging and backup restore.
4. Then move straight into Day 2's visible fixes (navbar, branding, role registration, demo accounts, profile API).
