#!/usr/bin/env python3
"""Monthly stratified MCQ analysis for fixed-model benchmark results."""

from __future__ import annotations

import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, Tuple


def load_jsonl(path: Path) -> List[dict]:
    rows: List[dict] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def parse_month(record: dict) -> str:
    date = record.get("date")
    if isinstance(date, str) and len(date) >= 7:
        return date[:7]

    item_id = record.get("id", "")
    if isinstance(item_id, str) and len(item_id) >= 8 and item_id[:8].isdigit():
        return f"{item_id[:4]}-{item_id[4:6]}"

    raise ValueError(f"Could not infer month from record: {record!r}")


def wilson_interval(k: int, n: int, z: float = 1.96) -> Tuple[float, float]:
    if n == 0:
        return 0.0, 0.0
    phat = k / n
    denom = 1.0 + z * z / n
    center = (phat + z * z / (2.0 * n)) / denom
    margin = z * math.sqrt((phat * (1.0 - phat) + z * z / (4.0 * n)) / n) / denom
    return center - margin, center + margin


def pct(num: float) -> str:
    return f"{100.0 * num:.2f}%"


def md_table(headers: List[str], rows: Iterable[Iterable[str]]) -> str:
    table_rows = [list(row) for row in rows]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for row in table_rows:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def analyze(
    benchmark_rows: List[dict], result_rows: List[dict], stable_min_count: int
) -> Dict[str, object]:
    benchmark_by_id: Dict[str, dict] = {}
    benchmark_month_counts: Counter[str] = Counter()
    benchmark_month_cat_counts: Dict[str, Counter[str]] = defaultdict(Counter)

    for row in benchmark_rows:
        item_id = row["id"]
        month = parse_month(row)
        category = str(row.get("gt_category_id", "UNK"))
        benchmark_by_id[item_id] = {
            "month": month,
            "category": category,
            "answer": row.get("answer"),
        }
        benchmark_month_counts[month] += 1
        benchmark_month_cat_counts[month][category] += 1

    month_stats: Dict[str, Dict[str, int]] = defaultdict(
        lambda: {"rows": 0, "valid": 0, "errors": 0, "correct": 0}
    )
    month_cat_stats: Dict[str, Dict[str, List[int]]] = defaultdict(
        lambda: defaultdict(lambda: [0, 0])
    )

    unknown_ids = 0
    for row in result_rows:
        item_id = row.get("id")
        if item_id not in benchmark_by_id:
            unknown_ids += 1
            continue
        benchmark_item = benchmark_by_id[item_id]
        month = benchmark_item["month"]
        category = benchmark_item["category"]

        month_stats[month]["rows"] += 1
        if "error" in row:
            month_stats[month]["errors"] += 1
            continue

        month_stats[month]["valid"] += 1
        month_cat_stats[month][category][1] += 1
        pred_answer = row.get("pred_answer")
        is_correct = row.get("correct") is True
        if row.get("correct") is None:
            is_correct = pred_answer is not None and pred_answer == benchmark_item["answer"]
        if is_correct:
            month_stats[month]["correct"] += 1
            month_cat_stats[month][category][0] += 1

    analyzed_months = sorted(month_stats.keys())
    stable_categories = [
        category
        for category in sorted(
            set().union(*[set(benchmark_month_cat_counts[m].keys()) for m in analyzed_months])
        )
        if all(benchmark_month_cat_counts[m][category] >= stable_min_count for m in analyzed_months)
    ]

    monthly_rows = []
    for month in analyzed_months:
        stats = month_stats[month]
        rows = stats["rows"]
        valid = stats["valid"]
        correct = stats["correct"]
        acc = correct / rows if rows else 0.0
        lo, hi = wilson_interval(correct, rows)

        stable_macro = ""
        if stable_categories:
            cat_scores = []
            for category in stable_categories:
                cat_correct, cat_total = month_cat_stats[month][category]
                if cat_total == 0:
                    continue
                cat_scores.append(cat_correct / cat_total)
            if cat_scores:
                stable_macro = pct(sum(cat_scores) / len(cat_scores))

        monthly_rows.append(
            {
                "month": month,
                "benchmark_n": benchmark_month_counts[month],
                "result_rows": stats["rows"],
                "valid_n": valid,
                "error_n": stats["errors"],
                "correct_n": correct,
                "accuracy": acc,
                "accuracy_pct": pct(acc),
                "wilson_low_pct": pct(lo),
                "wilson_high_pct": pct(hi),
                "stable_macro_accuracy_pct": stable_macro,
            }
        )

    total_rows = sum(s["rows"] for s in month_stats.values())
    total_valid = sum(s["valid"] for s in month_stats.values())
    total_errors = sum(s["errors"] for s in month_stats.values())
    total_correct = sum(s["correct"] for s in month_stats.values())

    return {
        "benchmark_total": len(benchmark_rows),
        "benchmark_month_counts": dict(sorted(benchmark_month_counts.items())),
        "total_rows": total_rows,
        "total_valid": total_valid,
        "total_errors": total_errors,
        "total_correct": total_correct,
        "coverage": total_rows / len(benchmark_rows) if benchmark_rows else 0.0,
        "valid_coverage": total_valid / len(benchmark_rows) if benchmark_rows else 0.0,
        "overall_accuracy": total_correct / total_rows if total_rows else 0.0,
        "overall_accuracy_on_valid_only": total_correct / total_valid if total_valid else 0.0,
        "monthly_rows": monthly_rows,
        "stable_categories": stable_categories,
        "unknown_ids": unknown_ids,
    }


def write_markdown(
    out_path: Path,
    benchmark_path: Path,
    result_summaries: List[Tuple[str, Dict[str, object]]],
    stable_min_count: int,
) -> None:
    lines: List[str] = []
    lines.append("# P0 Monthly MCQ Analysis")
    lines.append("")
    lines.append("Fixed-model monthly slice analysis on the released MCQ benchmark.")
    lines.append("")
    lines.append(f"- Benchmark: `{benchmark_path}`")
    lines.append(f"- Stable-category threshold: at least `{stable_min_count}` benchmark examples per analyzed month")
    lines.append("")

    if result_summaries:
        first_summary = result_summaries[0][1]
        dist_rows = [
            [month, str(count)]
            for month, count in first_summary["benchmark_month_counts"].items()
        ]
        lines.append("## Benchmark Month Distribution")
        lines.append("")
        lines.append(md_table(["Month", "Benchmark N"], dist_rows))
        lines.append("")

    coverage_rows = []
    for label, summary in result_summaries:
        coverage_rows.append(
            [
                label,
                str(summary["total_rows"]),
                str(summary["total_valid"]),
                str(summary["total_errors"]),
                pct(summary["coverage"]),
                pct(summary["valid_coverage"]),
                pct(summary["overall_accuracy"]),
                pct(summary["overall_accuracy_on_valid_only"]),
            ]
        )

    lines.append("## Result File Coverage")
    lines.append("")
    lines.append(
        md_table(
            [
                "Result File",
                "Rows",
                "Valid Rows",
                "Errors",
                "Row Coverage",
                "Valid Coverage",
                "Overall Accuracy",
                "Accuracy On Valid Only",
            ],
            coverage_rows,
        )
    )
    lines.append("")

    for label, summary in result_summaries:
        lines.append(f"## {label}")
        lines.append("")
        stable = summary["stable_categories"]
        if stable:
            lines.append(
                f"Stable categories used for category-controlled macro accuracy: `{', '.join(stable)}`."
            )
        else:
            lines.append("No stable categories met the threshold for all analyzed months.")
        lines.append("")
        month_rows = []
        for row in summary["monthly_rows"]:
            month_rows.append(
                [
                    row["month"],
                    str(row["benchmark_n"]),
                    str(row["valid_n"]),
                    str(row["error_n"]),
                    str(row["correct_n"]),
                    row["accuracy_pct"],
                    f"{row['wilson_low_pct']} to {row['wilson_high_pct']}",
                    row["stable_macro_accuracy_pct"] or "n/a",
                ]
            )
        lines.append(
            md_table(
                [
                    "Month",
                    "Benchmark N",
                    "Valid N",
                    "Errors",
                    "Correct",
                    "Accuracy",
                    "95% Wilson CI",
                    "Stable Macro Accuracy",
                ],
                month_rows,
            )
        )
        lines.append("")

    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", required=True, type=Path)
    parser.add_argument("--result", action="append", required=True, type=Path)
    parser.add_argument("--output-md", required=True, type=Path)
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--stable-min-count", type=int, default=5)
    args = parser.parse_args()

    benchmark_rows = load_jsonl(args.benchmark)
    result_summaries: List[Tuple[str, Dict[str, object]]] = []
    json_payload: Dict[str, object] = {
        "benchmark": str(args.benchmark),
        "stable_min_count": args.stable_min_count,
        "results": {},
    }

    for result_path in args.result:
        summary = analyze(benchmark_rows, load_jsonl(result_path), args.stable_min_count)
        label = str(result_path.parent.name)
        result_summaries.append((label, summary))
        json_payload["results"][label] = summary

    write_markdown(args.output_md, args.benchmark, result_summaries, args.stable_min_count)
    args.output_json.write_text(json.dumps(json_payload, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
