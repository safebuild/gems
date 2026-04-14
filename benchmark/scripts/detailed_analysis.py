#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Validate LaTeX table values against score/* outputs and report anomalies.
"""

import json
import sys
from decimal import Decimal, ROUND_HALF_EVEN
from pathlib import Path
from typing import Dict, Any, List, Tuple

# Ensure UTF-8 output on Windows
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")

FOLDER_TO_MODEL = {
    "claude-sonnet-4-5": "Claude-Sonnet-4.5",
    "gemini-3-flash-preview": "Gemini-3-Flash-Preview",
    "gpt-4o": "GPT-4o",
    "kimi-k2.5": "Kimi-K2.5",
    "qwen3-vl-plus": "Qwen3-VL-Plus",
    "gemma-3-12b-it": "Gemma-3-12B-IT",
    "glm-4.5v": "GLM-4.5V",
    "glm-4.6v": "GLM-4.6V",
    "InternVL3-8B": "InternVL3-8B",
    "llava-1.5-7b-hf": "LLaVA-1.5-7B-HF",
    "MiniCPM-V-4_5": "MiniCPM-V-4.5",
    "Qwen2.5-VL-7B-Instruct": "Qwen2.5-VL-7B-Instruct",
    "Qwen3-VL-4B-Instruct": "Qwen3-VL-4B-Instruct",
    "Qwen3-VL-8B-Instruct": "Qwen3-VL-8B-Instruct",
    "qwen3-vl-235b-a22b-instruct": "Qwen3-VL-235B-A22B-Instruct",
}

# Expected LaTeX table values (percent, one decimal)
EXPECTED_TABLE = {
    "Claude-Sonnet-4.5": (48.3, 56.2, 64.4, 50.6, 54.9),
    "Gemini-3-Flash-Preview": (55.8, 65.8, 67.6, 48.4, 59.4),
    "GPT-4o": (34.3, 43.8, 66.5, 50.7, 48.8),
    "Kimi-K2.5": (48.7, 67.7, 72.6, 53.7, 60.7),
    "Qwen3-VL-Plus": (40.3, 53.7, 79.9, 62.5, 59.1),
    "Gemma-3-12B-IT": (27.7, 40.0, 55.8, 40.5, 41.0),
    "GLM-4.5V": (33.7, 40.5, 57.7, 37.2, 42.3),
    "GLM-4.6V": (36.8, 40.2, 59.6, 39.3, 44.0),
    "InternVL3-8B": (38.6, 35.9, 50.8, 38.6, 41.0),
    "LLaVA-1.5-7B-HF": (25.3, 29.8, 38.2, 27.2, 30.1),
    "MiniCPM-V-4.5": (33.9, 43.5, 45.9, 31.7, 38.7),
    "Qwen2.5-VL-7B-Instruct": (36.7, 36.1, 57.2, 42.1, 43.0),
    "Qwen3-VL-4B-Instruct": (33.8, 42.6, 55.8, 42.6, 43.7),
    "Qwen3-VL-8B-Instruct": (35.5, 40.1, 42.2, 36.4, 38.6),
    "Qwen3-VL-235B-A22B-Instruct": (40.6, 51.6, 62.1, 51.3, 51.4),
}


def load_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def enumerate_models(score_dir: Path) -> List[Tuple[str, Path]]:
    models = []
    for folder in sorted(score_dir.iterdir()):
        if not folder.is_dir():
            continue
        mcq = folder / "mcq_scores.json"
        desc = folder / "desc_scores.json"
        if mcq.exists() and desc.exists():
            models.append((folder.name, folder))
    return models


def to_decimal(value: Any) -> Decimal:
    try:
        return Decimal(str(value))
    except Exception:
        return Decimal("0")


def compute_metrics(mcq: Dict[str, Any], desc: Dict[str, Any]) -> Dict[str, Decimal]:
    accuracy = to_decimal(mcq.get("accuracy", 0.0)) * Decimal("100")
    macro_recall = to_decimal(mcq.get("macro_recall", 0.0)) * Decimal("100")
    hazard_detection_rate = to_decimal(desc.get("score_breakdown", {}).get("hazard_detection_rate", 0.0)) * Decimal("100")
    description_quality = to_decimal(desc.get("score_breakdown", {}).get("description_quality_score_norm", 0.0)) * Decimal("100")
    overall = (accuracy + macro_recall + hazard_detection_rate + description_quality) / Decimal("4")
    return {
        "accuracy": accuracy,
        "macro_recall": macro_recall,
        "hazard_detection_rate": hazard_detection_rate,
        "description_quality": description_quality,
        "overall": overall,
    }


def round1(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.1"), rounding=ROUND_HALF_EVEN)


def main() -> int:
    score_dir = Path("score")
    if not score_dir.exists():
        print("[ERROR] score/ directory not found.")
        return 1

    models = enumerate_models(score_dir)
    if not models:
        print("[ERROR] No model folders with both mcq_scores.json and desc_scores.json.")
        return 1

    print("=" * 80)
    print("Table Validation vs score/* Outputs")
    print("=" * 80)

    results = []
    issues = []
    structural_anomalies = []

    for folder_name, folder_path in models:
        model_name = FOLDER_TO_MODEL.get(folder_name, folder_name)
        mcq_path = folder_path / "mcq_scores.json"
        desc_path = folder_path / "desc_scores.json"

        mcq = load_json(mcq_path)
        desc = load_json(desc_path)
        metrics = compute_metrics(mcq, desc)

        mcq_total = mcq.get("total")
        mcq_correct = mcq.get("correct")
        desc_total = desc.get("total_judgments")
        desc_valid = desc.get("total_samples")
        desc_errors = desc.get("total_errors")

        # Structural checks
        if "total_judgments" not in desc:
            structural_anomalies.append(f"{model_name}: missing total_judgments in desc_scores.json")
        if desc_total is not None and desc_valid is not None and desc_errors is not None:
            if desc_valid + desc_errors != desc_total:
                structural_anomalies.append(
                    f"{model_name}: total_samples + total_errors != total_judgments "
                    f"({desc_valid} + {desc_errors} != {desc_total})"
                )

        results.append({
            "folder": folder_name,
            "model": model_name,
            **metrics,
            "mcq_total": mcq_total,
            "mcq_correct": mcq_correct,
            "desc_total": desc_total,
            "desc_valid": desc_valid,
            "desc_errors": desc_errors,
        })

        # Table comparison if expected exists
        if model_name in EXPECTED_TABLE:
            exp_acc, exp_macro, exp_hazard, exp_desc, exp_overall = EXPECTED_TABLE[model_name]
            exp_acc_d = Decimal(str(exp_acc))
            exp_macro_d = Decimal(str(exp_macro))
            exp_hazard_d = Decimal(str(exp_hazard))
            exp_desc_d = Decimal(str(exp_desc))
            exp_overall_d = Decimal(str(exp_overall))

            act_acc = round1(metrics["accuracy"])
            act_macro = round1(metrics["macro_recall"])
            act_hazard = round1(metrics["hazard_detection_rate"])
            act_desc = round1(metrics["description_quality"])
            act_overall = round1(metrics["overall"])

            comparisons = [
                ("Accuracy", act_acc, exp_acc_d),
                ("Macro-Recall", act_macro, exp_macro_d),
                ("Hazard Detection Rate", act_hazard, exp_hazard_d),
                ("Description Quality", act_desc, exp_desc_d),
                ("Overall", act_overall, exp_overall_d),
            ]

            for label, actual, expected in comparisons:
                if abs(actual - expected) > Decimal("0.05"):
                    issues.append(
                        f"{model_name}: {label} mismatch (actual {actual:.1f}, expected {expected:.1f})"
                    )

    # Print computed table
    print("\nComputed Metrics (percent, 1 decimal):")
    print("-" * 80)
    print(f"{'Model':<35} {'Acc':>6} {'M-Rec':>6} {'HazDet':>7} {'DescQ':>6} {'Overall':>7}")
    print("-" * 80)
    for r in sorted(results, key=lambda x: x["model"].lower()):
        print(
            f"{r['model']:<35} {round1(r['accuracy']):>6.1f} {round1(r['macro_recall']):>6.1f} "
            f"{round1(r['hazard_detection_rate']):>7.1f} {round1(r['description_quality']):>6.1f} "
            f"{round1(r['overall']):>7.1f}"
        )

    # Report issues
    print("\nTable Mismatch Check:")
    print("-" * 80)
    if issues:
        for issue in issues:
            print(f"[MISMATCH] {issue}")
    else:
        print("[OK] No mismatches beyond rounding tolerance (0.05).")

    # Structural anomalies
    print("\nStructural Anomalies:")
    print("-" * 80)
    if structural_anomalies:
        for item in structural_anomalies:
            print(f"[WARN] {item}")
    else:
        print("[OK] No structural anomalies found.")

    # Totals consistency across models
    print("\nTotals Consistency:")
    print("-" * 80)
    mcq_totals = sorted({r["mcq_total"] for r in results if r["mcq_total"] is not None})
    desc_totals = sorted({r["desc_total"] for r in results if r["desc_total"] is not None})

    if len(mcq_totals) == 1:
        print(f"[OK] MCQ total consistent: {mcq_totals[0]}")
    else:
        print(f"[WARN] MCQ totals differ: {mcq_totals}")

    if len(desc_totals) == 1:
        print(f"[OK] Description total_judgments consistent: {desc_totals[0]}")
    else:
        print(f"[WARN] Description totals differ or missing: {desc_totals}")

    # Data quality note
    print("\nData Quality Note (errors affect denominators):")
    print("-" * 80)
    any_errors = False
    for r in sorted(results, key=lambda x: x["model"].lower()):
        if r["desc_errors"] and r["desc_total"]:
            any_errors = True
            rate = (r["desc_errors"] / r["desc_total"]) * 100.0
            print(
                f"{r['model']}: desc_errors={r['desc_errors']} / {r['desc_total']} "
                f"({rate:.1f}%)"
            )
    if not any_errors:
        print("No description errors reported across models.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
