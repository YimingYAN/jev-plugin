#!/usr/bin/env python3
"""Measure Jev accuracy by confidence band and suggest an auto-act threshold.

Input: a CSV with columns `label`, `prediction`, `confidence`, and optionally
`question` (to report each question separately). For Noul questions, put the
Noul probability in `confidence`, `yes`/`no` (or true/false, 1/0) in `label`,
and leave `prediction` empty: the script predicts yes at probability >= 0.5 and
treats max(p, 1-p) as confidence.

Example:
  python3 calibrate.py results.csv --target-accuracy 0.95 --min-items 20

Output per question: accuracy in confidence bands, and the lowest threshold at
which items at or above it reach the target accuracy, with how many items that
threshold would automate (coverage).
"""
import argparse
import csv
from collections import defaultdict

BANDS = [(0.9, 1.01), (0.8, 0.9), (0.7, 0.8), (0.6, 0.7), (0.5, 0.6), (0.0, 0.5)]
TRUTHY = {"yes", "true", "1", "y", "t"}


def norm(v: str) -> str:
    return (v or "").strip().lower()


def load(path):
    groups = defaultdict(list)
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            q = row.get("question") or "all"
            conf = float(row["confidence"])
            label = norm(row["label"])
            pred = norm(row.get("prediction", ""))
            if not pred:  # Noul mode
                pred_yes = conf >= 0.5
                pred = "yes" if pred_yes else "no"
                label = "yes" if label in TRUTHY else "no"
                conf = max(conf, 1 - conf)
            groups[q].append((conf, pred == label))
    return groups


def report(name, rows, target, min_items):
    n = len(rows)
    acc = sum(ok for _, ok in rows) / n
    print(f"\n== {name}: {n} items, overall accuracy {acc:.1%}")
    print(f"{'band':>12} {'items':>6} {'accuracy':>9}")
    for lo, hi in BANDS:
        band = [ok for c, ok in rows if lo <= c < hi]
        if band:
            label = f"{lo:.1f}-{min(hi, 1.0):.1f}"
            print(f"{label:>12} {len(band):>6} {sum(band) / len(band):>9.1%}")

    best = None
    for t in sorted({round(c, 2) for c, _ in rows}):
        above = [ok for c, ok in rows if c >= t]
        if len(above) < min_items:
            continue
        a = sum(above) / len(above)
        if a >= target:
            best = (t, a, len(above))
            break
    if best:
        t, a, k = best
        print(f"Suggested auto-act threshold: confidence >= {t:.2f} "
              f"-> {a:.1%} accurate, automates {k}/{n} ({k / n:.0%}); route the rest to review.")
    else:
        print(f"No threshold reaches {target:.0%} with at least {min_items} items. "
              "Rewrite or split the question, add context, or keep a person in the loop.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv")
    p.add_argument("--target-accuracy", type=float, default=0.95)
    p.add_argument("--min-items", type=int, default=20,
                   help="minimum items above a threshold for it to count")
    a = p.parse_args()
    for name, rows in sorted(load(a.csv).items()):
        report(name, rows, a.target_accuracy, a.min_items)
    print("\nRe-run whenever the Jev model version changes; confidence values can shift.")


if __name__ == "__main__":
    main()
