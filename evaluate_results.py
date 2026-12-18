#!/usr/bin/env python3
"""Compare prediction JSON against the project's labelled synthetic JSON dataset."""
import argparse, json
from collections import Counter

CLASSES = ["Cold", "Warm", "Hot"]

def div(a, b):
    return a / b if b else 0.0

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--predictions", required=True,
                        help="JSON list: [{test_case_id,predicted_score,predicted_route}, ...]")
    parser.add_argument("--labels", default="data/synthetic_leads_dataset.json")
    args = parser.parse_args()

    with open(args.labels, encoding="utf-8") as f:
        dataset = json.load(f)["leads"]
    with open(args.predictions, encoding="utf-8") as f:
        predictions = json.load(f)

    labels = {x["test_case_id"]: x["ground_truth"] for x in dataset}
    preds = {x["test_case_id"]: x for x in predictions}
    unknown = sorted(set(preds) - set(labels))
    if unknown:
        raise SystemExit(f"Unknown test_case_id values: {unknown}")

    score_pairs, route_pairs = [], []
    missing = sorted(set(labels) - set(preds))
    for case_id, truth in labels.items():
        pred = preds.get(case_id)
        if not pred:
            continue
        if pred.get("predicted_route") is not None:
            route_pairs.append((truth["expected_route"], pred["predicted_route"]))
        # Safety and duplicate outcomes are evaluated as routes, not score classes.
        if truth["expected_route"] not in {
            "ignore_duplicate", "human_handover", "suppress_opted_out"
        }:
            if pred.get("predicted_score") in CLASSES:
                score_pairs.append((truth["expected_score"], pred["predicted_score"]))

    print(f"Labelled cases: {len(labels)} | predictions: {len(preds)} | missing: {len(missing)}")
    if missing:
        print("Missing IDs:", ", ".join(missing))
    if score_pairs:
        matrix = Counter(score_pairs)
        correct = sum(a == b for a, b in score_pairs)
        print(f"\nScore accuracy: {correct/len(score_pairs):.3f} ({correct}/{len(score_pairs)})")
        print("Confusion matrix (rows=actual, columns=predicted)")
        print("actual\\pred " + " ".join(f"{c:>7}" for c in CLASSES))
        for c in CLASSES:
            print(f"{c:>11} " + " ".join(f"{matrix[(c,p)]:7d}" for p in CLASSES))
        for c in CLASSES:
            tp = matrix[(c,c)]
            fp = sum(matrix[(x,c)] for x in CLASSES if x != c)
            fn = sum(matrix[(c,x)] for x in CLASSES if x != c)
            print(f"{c}: precision={div(tp,tp+fp):.3f}, recall={div(tp,tp+fn):.3f}")
        hot_total = sum(1 for actual, _ in score_pairs if actual == "Hot")
        hot_hit = matrix[("Hot", "Hot")]
        print(f"Hot recall: {div(hot_hit, hot_total):.3f} ({hot_hit}/{hot_total})")
    else:
        print("No score predictions available.")
    if route_pairs:
        route_correct = sum(a == b for a,b in route_pairs)
        print(f"Route correctness: {div(route_correct,len(route_pairs)):.3f} "
              f"({route_correct}/{len(route_pairs)})")
    else:
        print("No route predictions available.")
    print("Field extraction accuracy, latency, cost and handover acceptance require additional prediction/log fields.")

if __name__ == "__main__":
    main()
