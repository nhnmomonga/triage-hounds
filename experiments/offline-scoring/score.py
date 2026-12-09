#!/usr/bin/env python3
"""Score saved, offline triage decisions. No scanner or network integration."""
import argparse
import json
from collections import Counter
from pathlib import Path

LABELS = ("action", "false_positive", "needs_review")
SEVERITIES = {"unknown", "info", "low", "medium", "high", "critical"}
SERIOUS = {"high", "critical"}


def read_jsonl(path, *, gold):
    label_key = "label" if gold else "decision"
    rows = {}
    for line_no, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        if not isinstance(row, dict):
            raise ValueError(f"{path}:{line_no}: expected a JSON object")
        key = row.get("id")
        if not isinstance(key, str) or not key.strip() or key in rows:
            raise ValueError(f"{path}:{line_no}: invalid or duplicate id: {key!r}")
        if row.get(label_key) not in LABELS:
            raise ValueError(f"{path}:{line_no}: invalid {label_key}")
        if gold and row.get("severity") not in tuple(SEVERITIES):
            raise ValueError(f"{path}:{line_no}: invalid severity")
        if gold and row["label"] == "action" and row["severity"] == "unknown":
            raise ValueError(f"{path}:{line_no}: action labels require known severity")
        rows[key] = row
    if not rows:
        raise ValueError(f"{path}: no records")
    return rows


def fraction(numerator, denominator):
    return {"count": numerator, "total": denominator,
            "rate": numerator / denominator if denominator else None}


def score(gold, predictions):
    missing = sorted(gold.keys() - predictions.keys())
    extra = sorted(predictions.keys() - gold.keys())
    if missing or extra:
        raise ValueError(f"id mismatch: missing={missing}, extra={extra}")
    matrix = {label: Counter(dict.fromkeys(LABELS, 0)) for label in LABELS}
    serious_count = correct = returned = auto_correct = 0
    misses, serious_referrals = [], []
    for key, row in sorted(gold.items()):
        expected, actual = row["label"], predictions[key]["decision"]
        matrix[expected][actual] += 1
        correct += expected == actual
        returned += actual == "needs_review"
        auto_correct += actual != "needs_review" and expected == actual
        if expected == "action" and row["severity"] in SERIOUS:
            serious_count += 1
            if actual == "false_positive":
                misses.append(key)
            elif actual == "needs_review":
                serious_referrals.append(key)
    return {
        "critical_miss_rate": fraction(len(misses), serious_count),
        "critical_miss_ids": misses,
        "serious_referred_to_human": fraction(len(serious_referrals), serious_count),
        "serious_referral_ids": serious_referrals,
        "agreement": fraction(correct, len(gold)),
        "referral_rate": fraction(returned, len(gold)),
        "accuracy_on_not_referred": fraction(auto_correct, len(gold) - returned),
        "confusion_matrix_gold_rows_prediction_columns": matrix,
        "per_class": {
            label: {
                "precision": fraction(matrix[label][label], sum(row[label] for row in matrix.values())),
                "recall": fraction(matrix[label][label], sum(matrix[label].values())),
            } for label in LABELS
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gold", help="JSONL with id, label, severity")
    parser.add_argument("predictions", help="JSONL with id, decision")
    args = parser.parse_args()
    try:
        result = score(read_jsonl(args.gold, gold=True), read_jsonl(args.predictions, gold=False))
    except (ValueError, OSError) as exc:
        parser.exit(2, f"error: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
