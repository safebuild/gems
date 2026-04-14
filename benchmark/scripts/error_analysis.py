#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Error analysis and plotting for selected models in score/*.
Outputs figures to analysis_outputs/.
"""

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, Any, List, Tuple

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")

# Category mapping (English)
CATEGORY_MAP = {
    "00": "No Hazard",
    "01": "Safety Management",
    "02": "Civilized Construction",
    "03": "Tube and Coupler Scaffold",
    "04": "Portal Frame Scaffold",
    "06": "Ring-lock Steel Pipe Scaffold",
    "08": "Cantilever Scaffold",
    "09": "Attached Self-climbing Scaffold",
    "10": "Suspended Working Platform",
    "12": "Foundation Pit Engineering",
    "15": "Underground Excavation",
    "20": "Working at Heights",
    "21": "Temporary Electrical Supply",
    "22": "Steel Structure Construction",
    "23": "Material Hoist",
    "24": "Construction Hoist",
    "25": "Tower Crane",
    "26": "Hoisting Operations",
    "29": "Confined Space",
    "30": "Construction Tools and Equipment",
}

DEFAULT_MODELS = [
    "Kimi-K2.5",
    "GPT-4o",
    "Gemini-3-Flash-Preview",
    "Qwen3-VL-4B-Instruct",
    "MiniCPM-V-4.5",
]

MODEL_TO_FOLDER = {
    "Kimi-K2.5": "kimi-k2.5",
    "GPT-4o": "gpt-4o",
    "Gemini-3-Flash-Preview": "gemini-3-flash-preview",
    "Qwen3-VL-4B-Instruct": "Qwen3-VL-4B-Instruct",
    "MiniCPM-V-4.5": "MiniCPM-V-4_5",
}


# Seaborn style
sns.set_theme(style="whitegrid", context="talk")


def load_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def resolve_models(names: List[str]) -> List[Tuple[str, Path]]:
    items = []
    for name in names:
        folder = MODEL_TO_FOLDER.get(name, name)
        folder_path = Path("score") / folder
        if not folder_path.exists():
            raise FileNotFoundError(f"Model folder not found for {name}: {folder_path}")
        items.append((name, folder_path))
    return items


def compute_overall_components(mcq: Dict[str, Any], desc: Dict[str, Any]) -> Dict[str, float]:
    accuracy = float(mcq.get("accuracy", 0.0)) * 100.0
    macro_recall = float(mcq.get("macro_recall", 0.0)) * 100.0
    hazard_detection_rate = float(desc.get("score_breakdown", {}).get("hazard_detection_rate", 0.0)) * 100.0
    description_quality = float(desc.get("score_breakdown", {}).get("description_quality_score_norm", 0.0)) * 100.0
    overall = (accuracy + macro_recall + hazard_detection_rate + description_quality) / 4.0
    return {
        "Accuracy": accuracy,
        "Macro-Recall": macro_recall,
        "Hazard Detection Rate": hazard_detection_rate,
        "Description Quality": description_quality,
        "Overall": overall,
    }


def plot_overall_components(model_data: Dict[str, Dict[str, float]], out_dir: Path) -> None:
    labels = list(model_data.keys())
    metrics = ["Accuracy", "Macro-Recall", "Hazard Detection Rate", "Description Quality", "Overall"]
    values = np.array([[model_data[m][k] for k in metrics] for m in labels])

    fig, ax = plt.subplots(figsize=(12, 6))
    x = np.arange(len(labels))
    width = 0.15

    for i, metric in enumerate(metrics):
        ax.bar(x + (i - 2) * width, values[:, i], width, label=metric)

    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=20, ha="right")
    ax.set_ylabel("Score (%)")
    ax.set_title("Overall and Component Scores")
    ax.legend(ncol=2, frameon=True)
    fig.tight_layout()
    fig.savefig(out_dir / "overall_components_bar.png", dpi=300)
    plt.close(fig)


def plot_error_rates(error_rates: Dict[str, float], out_dir: Path) -> None:
    labels = list(error_rates.keys())
    values = [error_rates[k] for k in labels]

    fig, ax = plt.subplots(figsize=(10, 5))
    x = np.arange(len(labels))
    ax.bar(x, values, color=sns.color_palette("Reds_r", n_colors=len(labels)))
    ax.set_ylabel("Error Rate (%)")
    ax.set_title("Description Error Rate by Model")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=20, ha="right")
    fig.tight_layout()
    fig.savefig(out_dir / "desc_error_rate.png", dpi=300)
    plt.close(fig)


def plot_desc_distributions(desc_scores: Dict[str, Dict[str, List[float]]], out_dir: Path) -> None:
    # final_score distribution
    fig, ax = plt.subplots(figsize=(10, 5))
    for model, scores in desc_scores.items():
        sns.kdeplot(scores["final_score"], ax=ax, label=model, fill=False)
    ax.set_xlabel("Final Score")
    ax.set_title("Description Final Score Distribution")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "desc_final_score_kde.png", dpi=300)
    plt.close(fig)

    # description_quality_score_norm distribution
    fig, ax = plt.subplots(figsize=(10, 5))
    for model, scores in desc_scores.items():
        sns.kdeplot(scores["description_quality_score_norm"], ax=ax, label=model, fill=False)
    ax.set_xlabel("Description Quality (Normalized)")
    ax.set_title("Description Quality Distribution")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "desc_quality_kde.png", dpi=300)
    plt.close(fig)

    # hazard detection rate as bar (mean)
    labels = list(desc_scores.keys())
    means = [np.mean(desc_scores[m]["hazard_detection_rate"]) for m in labels]
    fig, ax = plt.subplots(figsize=(10, 5))
    x = np.arange(len(labels))
    ax.bar(x, means, color=sns.color_palette("Blues_r", n_colors=len(labels)))
    ax.set_ylabel("Hazard Detection Rate")
    ax.set_title("Average Hazard Detection Rate (from judgments)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=20, ha="right")
    fig.tight_layout()
    fig.savefig(out_dir / "desc_hazard_rate_bar.png", dpi=300)
    plt.close(fig)


def plot_mcq_category_heatmap(category_acc: Dict[str, Dict[str, float]], out_dir: Path) -> None:
    # category_acc[model][cat_id] = accuracy
    models = list(category_acc.keys())
    categories = sorted({c for m in models for c in category_acc[m].keys()}, key=lambda x: int(x))
    data = np.array([[category_acc[m].get(c, np.nan) * 100.0 for c in categories] for m in models])

    labels = [f"{c} {CATEGORY_MAP.get(c, '')}".rstrip() for c in categories]

    fig, ax = plt.subplots(figsize=(max(12, len(categories) * 0.6), 6))
    sns.heatmap(
        data,
        ax=ax,
        cmap="mako",
        vmin=0,
        vmax=100,
        linewidths=0.3,
        linecolor="white",
        cbar_kws={"label": "Accuracy (%)"},
    )
    ax.set_yticks(np.arange(len(models)) + 0.5)
    ax.set_yticklabels(models, rotation=0)
    ax.set_xticks(np.arange(len(categories)) + 0.5)
    ax.set_xticklabels(labels, rotation=45, ha="right")
    ax.set_title("MCQ Per-Category Accuracy Heatmap (Mapped Labels)")
    fig.tight_layout()
    fig.savefig(out_dir / "mcq_category_accuracy_heatmap.png", dpi=300)
    plt.close(fig)


def plot_hazard_vs_quality(desc_scores: Dict[str, Dict[str, List[float]]], out_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 6))
    for model, scores in desc_scores.items():
        ax.scatter(
            scores["hazard_detection_rate"],
            scores["description_quality_score_norm"],
            label=model,
            alpha=0.3,
            s=12,
        )
    ax.set_xlabel("Hazard Detection Rate")
    ax.set_ylabel("Description Quality (Normalized)")
    ax.set_title("Hazard Detection vs Description Quality")
    ax.legend(markerscale=2)
    fig.tight_layout()
    fig.savefig(out_dir / "hazard_vs_quality_scatter.png", dpi=300)
    plt.close(fig)


def classify_error(reason: str) -> str:
    r = reason.lower()
    if "timeout" in r:
        return "Timeout"
    if "badrequest" in r or "invalid" in r or "参数" in r or "参数不合法" in r:
        return "BadRequest"
    if "missing or empty" in r:
        return "EmptyPrediction"
    if "model inference failed" in r:
        return "InferenceFailed"
    return "Other"


def plot_error_reason_breakdown(error_reasons: Dict[str, Counter], out_dir: Path) -> None:
    models = list(error_reasons.keys())
    categories = sorted({c for m in models for c in error_reasons[m].keys()})

    data = np.array([[error_reasons[m].get(c, 0) for c in categories] for m in models])
    fig, ax = plt.subplots(figsize=(10, 6))
    bottom = np.zeros(len(models))
    for i, cat in enumerate(categories):
        ax.bar(models, data[:, i], bottom=bottom, label=cat)
        bottom += data[:, i]

    ax.set_ylabel("Error Count")
    ax.set_title("Description Error Reasons (Stacked)")
    ax.set_xticks(np.arange(len(models)))
    ax.set_xticklabels(models, rotation=20, ha="right")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "desc_error_reason_stacked.png", dpi=300)
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description="Error analysis and plotting for selected models")
    parser.add_argument(
        "--models",
        type=str,
        default=",".join(DEFAULT_MODELS),
        help="Comma-separated model names",
    )
    parser.add_argument(
        "--out-dir",
        type=str,
        default="analysis_outputs",
        help="Directory to save figures",
    )
    args = parser.parse_args()

    model_names = [m.strip() for m in args.models.split(",") if m.strip()]
    resolved = resolve_models(model_names)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    overall_components = {}
    error_rates = {}
    desc_scores = {}
    category_acc = {}
    error_reasons = {}

    for model_name, folder in resolved:
        mcq_path = folder / "mcq_scores.json"
        desc_path = folder / "desc_scores.json"
        judg_path = folder / "desc_judgments.jsonl"

        mcq = load_json(mcq_path)
        desc = load_json(desc_path)
        overall_components[model_name] = compute_overall_components(mcq, desc)

        total_judgments = desc.get("total_judgments")
        total_samples = desc.get("total_samples", 0)
        total_errors = desc.get("total_errors", 0)
        if total_judgments is None:
            total_judgments = total_samples + total_errors
        error_rate = (total_errors / total_judgments) * 100.0 if total_judgments else 0.0
        error_rates[model_name] = error_rate

        # MCQ per-category
        cat_acc = {}
        for cat_id, stats in mcq.get("category_accuracy", {}).items():
            cat_acc[str(cat_id)] = stats.get("accuracy", 0.0)
        category_acc[model_name] = cat_acc

        # Description judgments distributions
        judgments = load_jsonl(judg_path)
        final_scores = []
        quality_scores = []
        hazard_rates = []
        reason_counter = Counter()
        for j in judgments:
            if j.get("error", False):
                reason = j.get("reasoning", "")
                reason_counter[classify_error(reason)] += 1
                continue
            final_scores.append(float(j.get("final_score", 0.0)))
            quality_scores.append(float(j.get("description_quality_score_norm", 0.0)))
            hazard_rates.append(float(j.get("hazard_detection_rate", 0.0)))

        if not final_scores:
            final_scores = [0.0]
        if not quality_scores:
            quality_scores = [0.0]
        if not hazard_rates:
            hazard_rates = [0.0]

        desc_scores[model_name] = {
            "final_score": final_scores,
            "description_quality_score_norm": quality_scores,
            "hazard_detection_rate": hazard_rates,
        }
        error_reasons[model_name] = reason_counter

    plot_overall_components(overall_components, out_dir)
    plot_error_rates(error_rates, out_dir)
    plot_desc_distributions(desc_scores, out_dir)
    plot_mcq_category_heatmap(category_acc, out_dir)
    plot_hazard_vs_quality(desc_scores, out_dir)
    plot_error_reason_breakdown(error_reasons, out_dir)

    print(f"Saved figures to: {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
