"""Evaluate the Day 4 local trip planner against a human-reviewed query set.

Run from the backend directory:
    python scripts/evaluate_planner.py
    python scripts/evaluate_planner.py --output ../docs/ghumantey/evaluation/D4_planner_eval_results.json

The script reads the query/judgment JSON, calls the same local planner used by
POST /ai/planner, and computes Precision@5, NDCG@5, hit rate, and latency.
It never calls an external AI service and never writes to the live database.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
from pathlib import Path
import sys

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.database import SessionLocal  # noqa: E402
from app.services.planner_service import plan_trip  # noqa: E402

DEFAULT_QUERIES_PATH = (
    BACKEND_DIR.parent
    / "docs"
    / "ghumantey"
    / "evaluation"
    / "D4_planner_eval_queries.json"
)
TOP_K = 5


def load_eval_set(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    queries = data.get("queries")
    if not isinstance(queries, list) or not queries:
        raise ValueError("Evaluation file must contain a non-empty 'queries' list.")
    for item in queries:
        if not item.get("query") or not isinstance(item.get("judgments"), dict):
            raise ValueError(f"Invalid evaluation item: {item.get('id', item)}")
    return data


def precision_at_k(retrieved_ids: list[int], judgments: dict[int, int], k: int) -> float:
    """Relevant results in top-k divided by k (missing results count as non-relevant)."""
    relevant_retrieved = sum(
        1 for destination_id in retrieved_ids[:k] if judgments.get(destination_id, 0) > 0
    )
    return relevant_retrieved / k


def dcg_at_k(grades: list[int], k: int) -> float:
    total = 0.0
    for rank, grade in enumerate(grades[:k], start=1):
        if grade > 0:
            total += (2**grade - 1) / math.log2(rank + 1)
    return total


def ndcg_at_k(retrieved_ids: list[int], judgments: dict[int, int], k: int) -> float:
    grades = [judgments.get(destination_id, 0) for destination_id in retrieved_ids[:k]]
    ideal_grades = sorted(judgments.values(), reverse=True)[:k]
    ideal = dcg_at_k(ideal_grades, k)
    if ideal == 0:
        return 0.0
    return dcg_at_k(grades, k) / ideal


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    position = (len(ordered) - 1) * pct
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    weight = position - lower
    return ordered[lower] * (1 - weight) + ordered[upper] * weight


def evaluate(db, eval_set: dict, top_k: int = TOP_K) -> dict:
    per_query = []
    for item in eval_set["queries"]:
        judgments = {
            int(destination_id): int(grade)
            for destination_id, grade in item["judgments"].items()
        }
        plan = plan_trip(db, item["query"], top_k=top_k)
        retrieved_ids = [
            result["destination_id"] for result in plan["results"]
        ]
        relevance = [
            {
                "destination_id": result["destination_id"],
                "destination_name": result["destination_name"],
                "grade": judgments.get(result["destination_id"], 0),
            }
            for result in plan["results"]
        ]
        relevant_retrieved = sum(1 for row in relevance if row["grade"] > 0)
        per_query.append(
            {
                "id": item.get("id"),
                "query": item["query"],
                "intent": item.get("intent"),
                "response_type": plan["response_type"],
                "returned_count": len(retrieved_ids),
                "relevant_retrieved": relevant_retrieved,
                "precision_at_5": round(
                    precision_at_k(retrieved_ids, judgments, top_k), 4
                ),
                "ndcg_at_5": round(
                    ndcg_at_k(retrieved_ids, judgments, top_k), 4
                ),
                "hit_at_5": relevant_retrieved > 0,
                "top1_relevant": bool(
                    retrieved_ids and judgments.get(retrieved_ids[0], 0) > 0
                ),
                "latency_ms": round(float(plan["latency_ms"]), 3),
                "model_version": plan["model_version"],
                "preferences": plan["preferences"],
                "results": relevance,
            }
        )

    count = len(per_query)
    precisions = [row["precision_at_5"] for row in per_query]
    ndcgs = [row["ndcg_at_5"] for row in per_query]
    latencies = [row["latency_ms"] for row in per_query]

    summary = {
        "query_count": count,
        "top_k": top_k,
        "mean_precision_at_5": round(statistics.mean(precisions), 4),
        "mean_ndcg_at_5": round(statistics.mean(ndcgs), 4),
        "hit_rate_at_5": round(
            sum(1 for row in per_query if row["hit_at_5"]) / count, 4
        ),
        "top1_relevance_rate": round(
            sum(1 for row in per_query if row["top1_relevant"]) / count, 4
        ),
        "mean_results_returned": round(
            statistics.mean(row["returned_count"] for row in per_query), 2
        ),
        "latency_ms_mean": round(statistics.mean(latencies), 2),
        "latency_ms_median": round(statistics.median(latencies), 2),
        "latency_ms_p95": round(percentile(latencies, 0.95), 2),
        "latency_ms_max": round(max(latencies), 2),
        "response_types": {
            response_type: sum(
                1 for row in per_query if row["response_type"] == response_type
            )
            for response_type in sorted({row["response_type"] for row in per_query})
        },
    }

    return {
        "eval_version": eval_set.get("version"),
        "reviewed_on": eval_set.get("reviewed_on"),
        "review_method": eval_set.get("review_method"),
        "summary": summary,
        "queries": per_query,
    }


def print_report(results: dict) -> None:
    print(f"Evaluation set: {results['eval_version']} ({results['reviewed_on']})")
    print(f"Queries: {results['summary']['query_count']} (top {results['summary']['top_k']})")
    print("")
    header = (
        f"{'ID':<7} {'P@5':>6} {'NDCG@5':>7} {'Rel':>4} "
        f"{'Ret':>4} {'ms':>8}  Query"
    )
    print(header)
    print("-" * len(header))
    for row in results["queries"]:
        print(
            f"{row['id']:<7} {row['precision_at_5']:>6.2f} "
            f"{row['ndcg_at_5']:>7.3f} {row['relevant_retrieved']:>4} "
            f"{row['returned_count']:>4} {row['latency_ms']:>8.2f}  {row['query']}"
        )
    print("")
    summary = results["summary"]
    print(f"Mean Precision@5: {summary['mean_precision_at_5']:.4f}")
    print(f"Mean NDCG@5:      {summary['mean_ndcg_at_5']:.4f}")
    print(f"Hit rate @5:      {summary['hit_rate_at_5']:.4f}")
    print(f"Top-1 relevant:   {summary['top1_relevance_rate']:.4f}")
    print(f"Mean results:     {summary['mean_results_returned']:.2f}")
    print(
        "Latency ms:       "
        f"mean {summary['latency_ms_mean']:.2f}, "
        f"median {summary['latency_ms_median']:.2f}, "
        f"p95 {summary['latency_ms_p95']:.2f}, "
        f"max {summary['latency_ms_max']:.2f}"
    )
    print(f"Response types:   {summary['response_types']}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--queries",
        type=Path,
        default=DEFAULT_QUERIES_PATH,
        help="Path to the human-reviewed evaluation JSON.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional path to save the full results as JSON.",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=TOP_K,
        help="Number of recommendations to evaluate (default: 5).",
    )
    args = parser.parse_args()

    eval_set = load_eval_set(args.queries)
    db = SessionLocal()
    try:
        results = evaluate(db, eval_set, top_k=args.top_k)
    finally:
        db.close()

    print_report(results)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("w", encoding="utf-8") as handle:
            json.dump(results, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
        print(f"\nSaved results to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
