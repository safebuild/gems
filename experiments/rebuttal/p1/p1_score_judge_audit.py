#!/usr/bin/env python3
"""
Score a filled P1 judge-audit CSV against the released judge outputs.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional


def parse_int(value: str) -> Optional[int]:
    text = str(value or "").strip()
    if not text:
        return None
    try:
        return int(text)
    except ValueError:
        return None


def parse_float(value: str) -> Optional[float]:
    text = str(value or "").strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def choose_human_score(row: Dict[str, str], prefix: str) -> Dict[str, Optional[int]]:
    hdr = parse_int(row.get(f"{prefix}_hazard_detection_rate", ""))
    dq = parse_int(row.get(f"{prefix}_description_quality_score", ""))
    return {"hdr": hdr, "dq": dq}


def primary_human_score(row: Dict[str, str]) -> Dict[str, Optional[int]]:
    adjudicated = choose_human_score(row, "adjudicated")
    if adjudicated["hdr"] is not None or adjudicated["dq"] is not None:
        return adjudicated
    auditor1 = choose_human_score(row, "auditor1")
    if auditor1["hdr"] is not None or auditor1["dq"] is not None:
        return auditor1
    return choose_human_score(row, "auditor2")


def secondary_human_score(row: Dict[str, str]) -> Dict[str, Optional[int]]:
    auditor1 = choose_human_score(row, "auditor1")
    auditor2 = choose_human_score(row, "auditor2")
    if auditor1["hdr"] is not None and auditor1["dq"] is not None and auditor2["hdr"] is not None and auditor2["dq"] is not None:
        return auditor2
    return {"hdr": None, "dq": None}


def summarize(rows: List[Dict[str, str]]) -> Dict[str, object]:
    total = 0
    hazard_exact = 0
    dq_exact = 0
    dq_within_one = 0
    dq_abs_error_sum = 0.0
    reason_counts = Counter()
    reason_breakdown = defaultdict(lambda: {"n": 0, "hazard_exact": 0, "dq_exact": 0, "dq_within_one": 0})

    auditor2_total = 0
    human_hazard_exact = 0
    human_dq_exact = 0
    human_dq_within_one = 0

    for row in rows:
        human = primary_human_score(row)
        judge_hdr = parse_int(row.get("judge_hazard_detection_rate", ""))
        judge_dq = parse_int(row.get("judge_description_quality_score", ""))
        if human["hdr"] is None or human["dq"] is None or judge_hdr is None or judge_dq is None:
            continue

        total += 1
        reason = row.get("sample_reason", "UNKNOWN")
        reason_counts[reason] += 1
        reason_breakdown[reason]["n"] += 1

        if human["hdr"] == judge_hdr:
            hazard_exact += 1
            reason_breakdown[reason]["hazard_exact"] += 1

        dq_delta = abs(human["dq"] - judge_dq)
        dq_abs_error_sum += dq_delta
        if human["dq"] == judge_dq:
            dq_exact += 1
            reason_breakdown[reason]["dq_exact"] += 1
        if dq_delta <= 1:
            dq_within_one += 1
            reason_breakdown[reason]["dq_within_one"] += 1

        second_human = secondary_human_score(row)
        if second_human["hdr"] is not None and second_human["dq"] is not None:
            auditor2_total += 1
            if human["hdr"] == second_human["hdr"]:
                human_hazard_exact += 1
            if human["dq"] == second_human["dq"]:
                human_dq_exact += 1
            if abs(human["dq"] - second_human["dq"]) <= 1:
                human_dq_within_one += 1

    by_reason = {}
    for reason, stats in sorted(reason_breakdown.items()):
        n = stats["n"] or 1
        by_reason[reason] = {
            "n": stats["n"],
            "hazard_exact_agreement": round(stats["hazard_exact"] / n, 4),
            "dq_exact_agreement": round(stats["dq_exact"] / n, 4),
            "dq_within_one": round(stats["dq_within_one"] / n, 4),
        }

    result = {
        "n_scored": total,
        "hazard_exact_agreement": round(hazard_exact / total, 4) if total else None,
        "dq_exact_agreement": round(dq_exact / total, 4) if total else None,
        "dq_within_one": round(dq_within_one / total, 4) if total else None,
        "dq_mean_absolute_error": round(dq_abs_error_sum / total, 4) if total else None,
        "by_reason": by_reason,
        "second_human_available": auditor2_total,
        "human_human_hazard_exact_agreement": round(human_hazard_exact / auditor2_total, 4) if auditor2_total else None,
        "human_human_dq_exact_agreement": round(human_dq_exact / auditor2_total, 4) if auditor2_total else None,
        "human_human_dq_within_one": round(human_dq_within_one / auditor2_total, 4) if auditor2_total else None,
    }
    return result


def write_md(path: Path, summary: Dict[str, object]) -> None:
    lines = [
        "# P1 Judge Audit Agreement",
        "",
        f"- Scored audit items: `{summary['n_scored']}`",
        f"- Judge vs human hazard exact agreement: `{summary['hazard_exact_agreement']}`",
        f"- Judge vs human description-quality exact agreement: `{summary['dq_exact_agreement']}`",
        f"- Judge vs human description-quality within-one agreement: `{summary['dq_within_one']}`",
        f"- Judge vs human mean absolute error on description quality: `{summary['dq_mean_absolute_error']}`",
        "",
        "## By Sample Reason",
        "",
    ]

    for reason, stats in summary["by_reason"].items():
        lines.append(
            f"- `{reason}`: n=`{stats['n']}`, hazard exact=`{stats['hazard_exact_agreement']}`, dq exact=`{stats['dq_exact_agreement']}`, dq within-one=`{stats['dq_within_one']}`"
        )

    if summary["second_human_available"]:
        lines.extend(
            [
                "",
                "## Human-Human Agreement",
                "",
                f"- Two-human rows: `{summary['second_human_available']}`",
                f"- Hazard exact agreement: `{summary['human_human_hazard_exact_agreement']}`",
                f"- Description-quality exact agreement: `{summary['human_human_dq_exact_agreement']}`",
                f"- Description-quality within-one agreement: `{summary['human_human_dq_within_one']}`",
            ]
        )

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def output_paths(prefix: Path) -> tuple[Path, Path]:
    return (
        prefix.parent / f"{prefix.name}.json",
        prefix.parent / f"{prefix.name}.md",
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("audit_csv")
    parser.add_argument(
        "--output-prefix",
        default="p1-judge-audit-agreement",
    )
    args = parser.parse_args()

    with open(args.audit_csv, "r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    summary = summarize(rows)
    output_prefix = Path(args.output_prefix)
    output_prefix.parent.mkdir(parents=True, exist_ok=True)
    json_path, md_path = output_paths(output_prefix)
    json_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_md(md_path, summary)
    print(f"Wrote audit agreement JSON: {json_path}")
    print(f"Wrote audit agreement MD: {md_path}")


if __name__ == "__main__":
    main()
