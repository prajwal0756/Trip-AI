# Day 4 Planner Evaluation Report (D4-04)

**Date:** 2026-12-25  
**Model version:** `ghumantey-local-planner-v1`  
**Evaluation set:** `docs/ghumantey/evaluation/D4_planner_eval_queries.json` (25 queries)  
**Full machine-readable results:** `docs/ghumantey/evaluation/D4_planner_eval_results.json`  
**Script:** `backend/scripts/evaluate_planner.py`

## What was evaluated

The Day 4 local planner (`POST /ai/planner` / `app.services.planner_service.plan_trip`)
was evaluated against 25 realistic Nepal travel queries. Each query has human-reviewed
relevance grades for destination IDs from the live destination dataset:

- **Grade 2** — strong match for intent, region, constraints, and season.
- **Grade 1** — partial or acceptable match (nearby area, weaker season, softer style).
- **Grade 0** — not relevant (IDs not listed in judgments).

The judgments were reviewed by inspecting the actual destination records (district, province,
category, travel type, activities, best season, budget, duration, and rating). No external AI
service was used; the same local planner code called by the API was scored directly. The
evaluation script calls `plan_trip` directly, so it does not create rows in
`recommendation_logs`; API logging is covered separately in `backend/tests/test_planner.py`.

## Scoring definitions

- **Precision@5** = relevant results in the top 5 divided by 5. Missing results count as
  non-relevant. This is why D4-Q22 (only one destination fits all hard filters) scores 0.20
  even though its single returned result is highly relevant.
- **NDCG@5** = graded DCG@5 divided by ideal DCG@5, using relevance grades 0/1/2 with
  `(2^grade - 1) / log2(rank + 1)`.
- **Hit@5 / Top-1 relevant** = whether at least one relevant result appears in the top 5 /
  at rank 1.
- **Latency** = wall-clock planner time in milliseconds, including database reads from the
  remote Neon database used during local development. It is an end-to-end local-to-Neon
  measurement, not a production server benchmark.

## Baseline results

| Metric | Value |
|---|---:|
| Queries | 25 |
| Mean Precision@5 | **0.8800** |
| Mean NDCG@5 | **0.8897** |
| Hit rate @5 | 1.0000 (25 / 25) |
| Top-1 relevant | 1.0000 (25 / 25) |
| Mean results returned per query | 4.84 |
| Latency mean | 337.92 ms |
| Latency median | 240.85 ms |
| Latency p95 | 494.60 ms |
| Latency max | 1,862.05 ms (first query, includes DB connection/warm-up) |
| Response types | 25 `recommendation`, 0 empty / 0 no-match |

Command used:

```bash
cd backend
python scripts/evaluate_planner.py --output ../docs/ghumantey/evaluation/D4_planner_eval_results.json
```

## Per-query results

| ID | Query | P@5 | NDCG@5 | Relevant / returned | Latency (ms) | Observation |
|---|---|---:|---:|---:|---:|---|
| D4-Q01 | 3 day cultural trip in Kathmandu Valley under NPR 10000 in October | 1.00 | 1.000 | 5 / 5 | 1862.05 | Strong; first-query latency includes remote DB warm-up. |
| D4-Q02 | Best heritage walk in Bhaktapur for a day | 0.20 | 0.483 | 1 / 5 | 292.74 | Weak: "for a day" duration and "heritage walk" activity are not extracted; generated Bhaktapur records outrank heritage sites. |
| D4-Q03 | Snow mountain view in Langtang in April | 0.80 | 0.695 | 4 / 5 | 227.76 | Good; one Rasuwa monastery row ranks above a relevant viewpoint. |
| D4-Q04 | 2 day hill station sunrise trip near Pokhara in December under 5000 | 0.80 | 0.834 | 4 / 5 | 231.69 | Good; Phewa Lake ranks second despite not being a hill-station sunrise spot. |
| D4-Q05 | Budget adventure trip in Kaski for 3 days under 15000 | 1.00 | 0.691 | 5 / 5 | 227.36 | All top 5 are relevant, but many have partial rather than strong adventure fit. |
| D4-Q06 | 5 day wildlife safari in Bardiya in November under 20000 | 1.00 | 0.817 | 5 / 5 | 226.08 | Good; budget/duration filters exclude generated lodges over NPR 20,000. |
| D4-Q07 | Cultural village trip in Ilam in October under 6000 | 1.00 | 0.912 | 5 / 5 | 221.98 | Strong; tea estates and cultural bazaars rank well. |
| D4-Q08 | Museum and heritage sightseeing in Patan for 1 day | 1.00 | 1.000 | 5 / 5 | 234.01 | Strong. |
| D4-Q09 | Monsoon waterfall trip in July under 5000 | 0.40 | 1.000 | 2 / 5 | 364.01 | Top 2 are the only judged July-accessible waterfalls; 3 non-waterfall rows follow because waterfall is not a hard activity filter and July season is soft. |
| D4-Q10 | Religious temple visit in Kathmandu for one day | 1.00 | 0.769 | 5 / 5 | 238.28 | Good; major temples rank first, generated shrines follow. |
| D4-Q11 | Family easy trip in Chitwan with nature walk | 1.00 | 1.000 | 5 / 5 | 240.51 | Good under the reviewed partial-match rules; generated Chitwan rows are Moderate rather than Easy. |
| D4-Q12 | Camping and trekking in Manang in April under 50000 | 1.00 | 1.000 | 5 / 5 | 236.00 | Strong; budget filter picks appropriate Manang trekking rows. |
| D4-Q13 | Adventure paragliding trip in Pokhara for 2 days | 1.00 | 1.000 | 5 / 5 | 246.85 | Sarangkot ranks first; other Kaski adventure rows follow. |
| D4-Q14 | Bird watching and nature walk in Chitwan in winter | 1.00 | 1.000 | 5 / 5 | 249.22 | Good; all top 5 have bird watching and Oct-Mar season. |
| D4-Q15 | Shopping and local food in Kathmandu in September | 0.80 | 1.000 | 4 / 5 | 240.85 | Thamel Bazaar first; Pashupatinath is a non-food/shopping 5th result. |
| D4-Q16 | Luxury comfortable mountain trip in Gandaki | 1.00 | 0.799 | 5 / 5 | 266.34 | All top 5 are partial/strong mountain matches; "luxury" is a soft heuristic (rating + budget), not true accommodation data. |
| D4-Q17 | 4 day pilgrimage trip to Lumbini under 10000 | 1.00 | 0.686 | 5 / 5 | 293.10 | All relevant, but many generated Lumbini-province shrine rows score similarly. |
| D4-Q18 | Village homestay experience in Gandaki for 2 days in November | 1.00 | 0.972 | 5 / 5 | 268.03 | Strong; named homestay villages rank first. |
| D4-Q19 | 7 day trekking trip in Annapurna region | 1.00 | 0.774 | 5 / 5 | 459.46 | All top 5 relevant; "Annapurna region" is not a stored region alias, so matching relies on style/activity rather than a hard region filter. |
| D4-Q20 | Relaxing boating trip at Rara Lake in May under 35000 | 1.00 | 1.000 | 5 / 5 | 305.23 | Rara Lake first; four nearby Mugu alternatives follow. |
| D4-Q21 | Peaceful lake trip near Pokhara for 2 days in October under 8000 | 0.80 | 0.895 | 4 / 5 | 239.81 | Phewa and Begnas rank well; Sededi (not a lake) appears in top 5. |
| D4-Q22 | Family wildlife safari in Chitwan under 10000 for 3 days | 0.20 | 1.000 | 1 / 1 | 231.76 | Only one real match fits the strict constraints; low P@5 is the denominator effect, NDCG is perfect. |
| D4-Q23 | Adventure trekking in Everest region for 14 days | 1.00 | 0.912 | 5 / 5 | 228.12 | Strong; Everest/Sagarmatha/Kala Patthar results rank first. |
| D4-Q24 | Budget friendly nature trip in March with bird watching | 1.00 | 1.000 | 5 / 5 | 503.39 | Strong; low-cost birdwatching destinations rank first. |
| D4-Q25 | October trip to Mustang | 1.00 | 1.000 | 5 / 5 | 313.34 | Strong; Mustang highlights rank first. |

## Known limitations

1. **Rule-based parsing, not semantic understanding.** The planner uses dictionaries and
   patterns. Synonyms, misspellings, conversational phrasing, and some regional names are
   missed. Example: "for a day" was not recognized as a 1-day duration in D4-Q02, and
   "heritage walk" was not extracted as a specific activity. "Annapurna region" is also not a
   single stored region/district, so it is not used as a hard filter (D4-Q19).
2. **Soft activity/month matching lets non-matches into top 5.** D4-Q09 shows the top 2
   waterfalls, then three unrelated destinations because the query only had month/budget hard
   filters and the remaining activity signal is lexical/soft. D4-Q15 similarly adds
   Pashupatinath as a 5th result for shopping/food.
3. **Strict hard filters can return fewer than 5 results.** Budget, duration, and region are
   hard filters. D4-Q22 has only one matching destination, so standard Precision@5 with a
   denominator of 5 reports 0.20 even though returning that one result is correct. The API
   returns a helpful `no_matches` message when zero destinations fit.
4. **Dataset quality affects ranking.** Some imported/generated records have odd names,
   mismatched categories, or duplicate-like values (for example, a 1-day "Annapurna Base
   Camp (ABC)" duplicate next to the 12-day record). These can rank highly and lower NDCG.
   Day 3 QA documented the dataset; further cleanup is a later data task.
5. **Small, single-reviewer evaluation set.** The 25 queries and grades are a baseline,
   reviewed against the real records, but judgments are subjective and mostly single-reviewer.
   They should be expanded with real traveller queries and feedback from `recommendation_logs`
   after launch.
6. **Latency is measured against remote Neon.** The mean includes database reads over the
   network to Neon; the first query in a run was about 1.86 s due to connection/warm-up.
   Median (~241 ms) and p95 (~495 ms) are steadier indicators for this local-to-Neon setup.
   No production load test has been done.
7. **No frontend planner page yet.** Day 4 delivers the backend endpoint, legacy `/ai/query`
   local fallback, logging, and evaluation. The guest-facing unified AI Planner page is Day 5
   (D5-01). The existing mock assistant component remains installed and is not mounted as
   `/ai-assistant`.

## How to read this baseline

This is an honest first baseline, not a claim of production accuracy. The planner returns a
useful top result for all 25 reviewed queries and averages 0.88 Precision@5 / 0.89 NDCG@5,
but multi-constraint queries can still return extra weak results, and phrasing outside the
dictionary can fail. Improvements should be measured against this same set and a growing
human-reviewed set before making accuracy claims on public pages.
