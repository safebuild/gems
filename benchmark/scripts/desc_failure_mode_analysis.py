#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analyze Description task failure modes based on LLM-as-a-judge judgments.

Per-model inputs (folder is under both score/ and result/):
  - score/<model>/desc_judgments.jsonl
  - result/<model>/description.jsonl
Shared inputs:
  - data/SafeBuild_mixed_description.jsonl
  - data/category.txt

Outputs (per model) to --out-dir:
  - desc_failure_modes_<model>_cases.csv
  - desc_failure_modes_<model>_summary.json
  - desc_failure_modes_<model>_writeup.md

If multiple models are provided:
  - desc_failure_modes_compare_summary.csv
  - desc_failure_modes_compare_writeup.md
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple


def _ensure_utf8_stdio() -> None:
    if sys.platform == "win32":
        import io

        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")


def load_jsonl(path: Path) -> Iterable[Dict[str, Any]]:
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)


def safe_lower(text: Any) -> str:
    return str(text or "").lower()


MODEL_ALIASES = {
    "kimi-k2.5": "kimi-k2.5",
    "k2.5": "kimi-k2.5",
    "kimi": "kimi-k2.5",
    "qwen3-4b-instruct": "Qwen3-VL-4B-Instruct",
    "qwen3-vl-4b-instruct": "Qwen3-VL-4B-Instruct",
    "qwen3-4b": "Qwen3-VL-4B-Instruct",
    "qwen3": "Qwen3-VL-4B-Instruct",
    "qwen3-vl-4b": "Qwen3-VL-4B-Instruct",
}


FAILURE_MODES: Dict[str, Dict[str, str]] = {
    "JUDGE_ERROR": {"zh": "评测异常（Judge 运行错误）", "en": "JUDGE_ERROR"},
    "DATASET_CONFLICT": {"zh": "标注冲突/GT 可能错误（不计入模型错误）", "en": "DATASET_CONFLICT"},
    "EMPTY_PRED": {"zh": "输出缺失/为空", "en": "EMPTY_PRED"},
    "FALSE_POSITIVE_SAFE": {"zh": "无隐患误报（GT=00 但模型报隐患）", "en": "FALSE_POSITIVE_SAFE"},
    "FALSE_NEGATIVE_SAFE_CLAIM": {"zh": "有隐患漏报（模型宣称安全/无隐患）", "en": "FALSE_NEGATIVE_SAFE_CLAIM"},
    "WRONG_HAZARD_HALLUCINATION": {"zh": "错检/跑偏（描述了与 GT 不相关的隐患）", "en": "WRONG_HAZARD_HALLUCINATION"},
    "MISS_KEY_ASPECTS": {"zh": "检测到隐患但遗漏关键要素（不够全面）", "en": "MISS_KEY_ASPECTS"},
    "LOW_SPECIFICITY": {"zh": "描述笼统/不具体（细节不足）", "en": "LOW_SPECIFICITY"},
}


DATASET_CONFLICT_PHRASES = [
    "ground truth incorrectly",
    "ground truth is incorrect",
    "whereas the ground truth incorrectly",
]

SAFE_CLAIM_RE = re.compile(
    r"(no hazard|hazard[- ]free|safe|orderly|compliant|no visible.*hazard)",
    re.IGNORECASE,
)

HALLUCINATION_REASON_PHRASES = [
    "introduces unrelated hazards",
    "not part of the ground truth",
    "unrelated hazard",
    "instead, it",
]

MISS_KEY_PATTERNS = [
    "does not mention",
    "does not address",
    "omits",
    "missing",
    "not explicitly reference",
]

LOW_SPEC_PATTERNS = [
    "too general",
    "vague",
    "lacks detail",
    "not specific",
]


SYNONYMS: Dict[str, List[str]] = {
    "scaffold": ["scaffold", "scaffolding"],
    "signage": ["signage", "sign", "warning sign", "notice", "warning signage"],
    "power box": ["power box", "electrical box", "distribution box", "breaker box", "electrical panel"],
    "cables": ["cables", "cable", "wire", "wires", "cord", "cords"],
    "helmet": ["helmet", "hard hat", "hardhat"],
    "guardrail": ["guardrail", "guard rail", "handrail", "railing"],
    "barrier": ["barrier", "barricade", "fence", "guardrail", "guard rail"],
    "safety net": ["safety net", "netting", "safety mesh", "mesh"],
    "wooden planks": ["wooden plank", "wooden planks", "plank", "planks", "board", "boards"],
    "open pit": ["open pit", "pit", "hole", "excavation", "trench", "opening", "shaft"],
    "fire extinguisher": ["fire extinguisher", "extinguisher"],
    "rebar": ["rebar", "reinforcing bar", "reinforcement bar", "steel bar"],
}

SCAFFOLDING_CATS = {"03", "04", "06", "08", "09", "10"}
EXCAVATION_CATS = {"12", "15"}
LIFTING_CATS = {"23", "24", "25", "26"}


def parse_category_map(path: Path) -> Dict[str, str]:
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8", errors="replace").replace("\n", " ")
    pairs = re.findall(r"(\d{2})\s+([^\d]+?)(?=\s+\d{2}\s+|$)", text)
    return {cid: name.strip() for cid, name in pairs}


def is_dataset_conflict(reasoning: str) -> bool:
    r = safe_lower(reasoning)
    return any(p in r for p in DATASET_CONFLICT_PHRASES)


def is_empty_pred(pred: str, reasoning: str) -> bool:
    if not pred or not pred.strip():
        return True
    return "missing or empty pred_description" in safe_lower(reasoning)


def extract_judge_criteria(gt_row: Dict[str, Any]) -> Dict[str, Any]:
    crit = gt_row.get("judge_criteria")
    return crit if isinstance(crit, dict) else {}


def theme_codes(gt_category_id: str, judge_criteria: Dict[str, Any]) -> List[str]:
    codes: List[str] = []
    key_objects = judge_criteria.get("key_objects") or []
    violation = judge_criteria.get("violation") or ""
    blob = " ".join([safe_lower(violation)] + [safe_lower(x) for x in key_objects])

    def add(code: str) -> None:
        if code not in codes:
            codes.append(code)

    if any(k in blob for k in ("signage", "warning sign", "notice")):
        add("SIGNAGE")
    if any(
        k in blob
        for k in (
            "barrier",
            "guardrail",
            "guard rail",
            "fence",
            "cover",
            "unguarded",
            "unprotected",
            "opening",
        )
    ):
        add("BARRIER_GUARDRAIL")
    if any(k in blob for k in ("messy", "scattered", "debris", "housekeeping", "organization", "organised", "clutter")):
        add("HOUSEKEEPING")
    if gt_category_id == "21" or any(k in blob for k in ("cable", "wire", "power box", "electrical")):
        add("ELECTRICAL")
    if gt_category_id in SCAFFOLDING_CATS or any(
        k in blob for k in ("scaffold", "plank", "toe-board", "toe board", "safety net", "netting", "mesh")
    ):
        add("SCAFFOLDING")
    if gt_category_id in EXCAVATION_CATS or any(k in blob for k in ("pit", "trench", "excavation", "opening", "shaft", "hole")):
        add("EXCAVATION_OPENING")
    if gt_category_id in LIFTING_CATS or any(k in blob for k in ("crane", "hoist", "lifting", "load")):
        add("LIFTING_CRANE")
    if any(k in blob for k in ("helmet", "hard hat", "harness", "ppe")):
        add("PPE")
    if not codes:
        add("OTHER")
    return codes


def normalize_key_object(obj: str) -> Tuple[str, List[str]]:
    display = str(obj or "").strip()
    o = display.lower()
    variants = SYNONYMS.get(o)
    if variants:
        return display, [v.lower() for v in variants]

    vs = {o}
    if o.endswith("s") and len(o) > 3:
        vs.add(o[:-1])
    else:
        vs.add(o + "s")
    return display, sorted(vs)


def key_object_coverage(pred: str, judge_criteria: Dict[str, Any]) -> Tuple[List[str], Optional[float]]:
    objs = judge_criteria.get("key_objects") or []
    if not isinstance(objs, list) or not objs:
        return [], None

    pred_l = safe_lower(pred)
    missing: List[str] = []
    for obj in objs:
        display, variants = normalize_key_object(str(obj))
        if not any(v and v in pred_l for v in variants):
            missing.append(display)
    coverage = (len(objs) - len(missing)) / len(objs) if objs else None
    return missing, coverage


def classify_failure_mode(
    *,
    judge_error: bool,
    dataset_conflict: bool,
    gt_category_id: str,
    pred_description: str,
    hazard_detection_rate: Optional[float],
    final_score: Optional[float],
    reasoning: str,
) -> str:
    if judge_error:
        return "JUDGE_ERROR"
    if dataset_conflict:
        return "DATASET_CONFLICT"
    if is_empty_pred(pred_description, reasoning):
        return "EMPTY_PRED"

    hdr = float(hazard_detection_rate or 0.0)
    fs = float(final_score or 0.0)
    r = safe_lower(reasoning)

    if hdr == 0.0:
        if gt_category_id == "00":
            return "FALSE_POSITIVE_SAFE"
        if SAFE_CLAIM_RE.search(pred_description or ""):
            return "FALSE_NEGATIVE_SAFE_CLAIM"
        if any(p in r for p in HALLUCINATION_REASON_PHRASES):
            return "WRONG_HAZARD_HALLUCINATION"
        return "WRONG_HAZARD_HALLUCINATION"

    if hdr == 1.0 and fs <= 0.5:
        if any(p in r for p in MISS_KEY_PATTERNS):
            return "MISS_KEY_ASPECTS"
        if any(p in r for p in LOW_SPEC_PATTERNS):
            return "LOW_SPECIFICITY"
        return "LOW_SPECIFICITY"

    return "OK"


def is_major_failure(hazard_detection_rate: Optional[float], final_score: Optional[float]) -> bool:
    hdr = float(hazard_detection_rate or 0.0)
    fs = float(final_score or 0.0)
    return hdr == 0.0 or fs <= 0.5


def reasoning_excerpt(text: str, max_len: int = 260) -> str:
    t = str(text or "").replace("\n", " ").strip()
    if len(t) <= max_len:
        return t
    return t[: max_len - 1].rstrip() + "…"


def pct(n: int, d: int) -> float:
    return 0.0 if d <= 0 else 100.0 * n / d


def format_pct(n: int, d: int) -> str:
    return f"{pct(n, d):.1f}%"


@dataclass(frozen=True)
class CaseRow:
    id: str
    image_path: str
    gt_category_id: str
    gt_category_name: str
    gt_description: str
    pred_description: str
    hazard_detection_rate: Optional[float]
    quality_norm: Optional[float]
    final_score: Optional[float]
    reasoning: str
    failure_mode_code: str
    failure_mode_zh: str
    failure_mode_en: str
    is_dataset_conflict: bool
    theme_codes: List[str]
    missing_key_objects: List[str]
    coverage_ratio: Optional[float]


def analyze_model(model_folder: str, out_dir: Path) -> Dict[str, Any]:
    score_dir = Path("score") / model_folder
    result_dir = Path("result") / model_folder
    judgments_path = score_dir / "desc_judgments.jsonl"
    preds_path = result_dir / "description.jsonl"
    gt_path = Path("data") / "SafeBuild_mixed_description.jsonl"
    category_path = Path("data") / "category.txt"

    if not judgments_path.exists():
        raise FileNotFoundError(f"Judgments not found: {judgments_path}")
    if not preds_path.exists():
        raise FileNotFoundError(f"Predictions not found: {preds_path}")
    if not gt_path.exists():
        raise FileNotFoundError(f"GT dataset not found: {gt_path}")

    category_map = parse_category_map(category_path)

    gt_by_id: Dict[str, Dict[str, Any]] = {}
    for row in load_jsonl(gt_path):
        rid = str(row.get("id", "")).strip()
        if rid:
            gt_by_id[rid] = row

    pred_by_id: Dict[str, str] = {}
    for row in load_jsonl(preds_path):
        rid = str(row.get("id", "")).strip()
        if not rid:
            continue
        pred_by_id[rid] = str(row.get("pred_description") or row.get("raw_response") or "")

    cases: List[CaseRow] = []

    total_rows = 0
    judge_error_rows = 0
    dataset_conflict_rows = 0
    missing_gt_rows = 0
    missing_pred_rows = 0

    ok_or_minor_in_base = 0
    major_failures_in_base = 0

    mode_counter_major = Counter()
    theme_counter_major = Counter()
    mode_theme_major = Counter()
    cat_counter_major = Counter()

    for j in load_jsonl(judgments_path):
        total_rows += 1

        sid = str(j.get("id", "")).strip()
        judge_error = bool(j.get("error", False))
        reasoning = str(j.get("reasoning") or "")

        if judge_error:
            judge_error_rows += 1

        gt = gt_by_id.get(sid)
        if not gt:
            missing_gt_rows += 1
            gt = {}

        judge_criteria = extract_judge_criteria(gt)
        gt_cat = str(gt.get("gt_category_id") or "")
        gt_cat_name = category_map.get(gt_cat, "")
        gt_desc = str(gt.get("gt_description") or "")
        image_path = str(gt.get("image_path") or "")

        pred_desc = pred_by_id.get(sid)
        if pred_desc is None:
            missing_pred_rows += 1
            pred_desc = ""

        hdr = j.get("hazard_detection_rate")
        qn = j.get("description_quality_score_norm")
        fs = j.get("final_score")

        ds_conflict = (not judge_error) and is_dataset_conflict(reasoning)
        if ds_conflict:
            dataset_conflict_rows += 1

        mode = classify_failure_mode(
            judge_error=judge_error,
            dataset_conflict=ds_conflict,
            gt_category_id=gt_cat,
            pred_description=pred_desc,
            hazard_detection_rate=hdr,
            final_score=fs,
            reasoning=reasoning,
        )

        mode_zh = FAILURE_MODES.get(mode, {"zh": mode}).get("zh", mode)
        mode_en = FAILURE_MODES.get(mode, {"en": mode}).get("en", mode)

        themes = theme_codes(gt_cat, judge_criteria)
        missing, coverage = key_object_coverage(pred_desc, judge_criteria)

        valid_for_model_error = (not judge_error) and (not ds_conflict)
        is_major = valid_for_model_error and is_major_failure(hdr, fs)
        if valid_for_model_error and not is_major:
            ok_or_minor_in_base += 1
        if is_major:
            major_failures_in_base += 1
            if mode == "OK":
                mode = "LOW_SPECIFICITY"
                mode_zh = FAILURE_MODES[mode]["zh"]
                mode_en = FAILURE_MODES[mode]["en"]
            mode_counter_major[mode] += 1
            for t in themes:
                theme_counter_major[t] += 1
                mode_theme_major[(mode, t)] += 1
            cat_counter_major[gt_cat] += 1

        cases.append(
            CaseRow(
                id=sid,
                image_path=image_path,
                gt_category_id=gt_cat,
                gt_category_name=gt_cat_name,
                gt_description=gt_desc,
                pred_description=pred_desc,
                hazard_detection_rate=float(hdr) if hdr is not None else None,
                quality_norm=float(qn) if qn is not None else None,
                final_score=float(fs) if fs is not None else None,
                reasoning=reasoning,
                failure_mode_code=mode,
                failure_mode_zh=mode_zh,
                failure_mode_en=mode_en,
                is_dataset_conflict=ds_conflict,
                theme_codes=themes,
                missing_key_objects=missing,
                coverage_ratio=coverage,
            )
        )

    valid_excl_judge_error = total_rows - judge_error_rows
    model_error_base_excl_conflict = valid_excl_judge_error - dataset_conflict_rows
    if model_error_base_excl_conflict < 0:
        raise RuntimeError("Invalid counts: model_error_base_excl_conflict < 0")

    major_cases = [
        c
        for c in cases
        if c.failure_mode_code not in ("JUDGE_ERROR", "DATASET_CONFLICT")
        and is_major_failure(c.hazard_detection_rate, c.final_score)
    ]
    major_cases_sorted = sorted(
        major_cases,
        key=lambda c: (
            float(c.final_score if c.final_score is not None else 1.0),
            float(c.hazard_detection_rate if c.hazard_detection_rate is not None else 1.0),
            len(c.pred_description or ""),
        ),
    )
    examples_by_mode: Dict[str, List[CaseRow]] = defaultdict(list)
    for c in major_cases_sorted:
        if len(examples_by_mode[c.failure_mode_code]) >= 3:
            continue
        examples_by_mode[c.failure_mode_code].append(c)

    out_dir.mkdir(parents=True, exist_ok=True)
    safe_model_name = model_folder.replace("/", "_")

    cases_csv = out_dir / f"desc_failure_modes_{safe_model_name}_cases.csv"
    with cases_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "id",
                "image_path",
                "gt_category_id",
                "gt_category_name",
                "failure_mode_zh",
                "failure_mode_en",
                "final_score",
                "hazard_detection_rate",
                "quality_norm",
                "theme_codes",
                "missing_key_objects",
                "reasoning_excerpt",
                "pred_description",
                "gt_description",
                "failure_mode_code",
                "is_dataset_conflict",
                "coverage_ratio",
            ]
        )
        for c in cases:
            w.writerow(
                [
                    c.id,
                    c.image_path,
                    c.gt_category_id,
                    c.gt_category_name,
                    c.failure_mode_zh,
                    c.failure_mode_en,
                    "" if c.final_score is None else f"{c.final_score:.3f}",
                    "" if c.hazard_detection_rate is None else f"{c.hazard_detection_rate:.0f}",
                    "" if c.quality_norm is None else f"{c.quality_norm:.2f}",
                    "|".join(c.theme_codes),
                    "|".join(c.missing_key_objects),
                    reasoning_excerpt(c.reasoning),
                    c.pred_description,
                    c.gt_description,
                    c.failure_mode_code,
                    "true" if c.is_dataset_conflict else "false",
                    "" if c.coverage_ratio is None else f"{c.coverage_ratio:.3f}",
                ]
            )

    top_mode_theme = [
        {"failure_mode": m, "theme": t, "count": n}
        for (m, t), n in mode_theme_major.most_common(30)
    ]
    top_cats = [
        {
            "gt_category_id": cid,
            "count": n,
            "name": category_map.get(cid, ""),
        }
        for cid, n in cat_counter_major.most_common(20)
    ]

    summary = {
        "model_folder": model_folder,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "paths": {
            "judgments": str(judgments_path),
            "predictions": str(preds_path),
            "ground_truth": str(gt_path),
        },
        "counts": {
            "total_judgments_rows": total_rows,
            "judge_error_rows": judge_error_rows,
            "valid_judgments_excl_judge_error": valid_excl_judge_error,
            "dataset_conflict_rows_in_valid": dataset_conflict_rows,
            "model_error_base_excl_conflict": model_error_base_excl_conflict,
            "major_failures_in_base": major_failures_in_base,
            "major_failure_rate_in_base_pct": round(pct(major_failures_in_base, model_error_base_excl_conflict), 3),
            "ok_or_minor_in_base": ok_or_minor_in_base,
            "missing_gt_rows": missing_gt_rows,
            "missing_pred_rows": missing_pred_rows,
        },
        "major_failure_mode_counts": dict(mode_counter_major),
        "major_failure_mode_pct": {
            k: round(pct(v, major_failures_in_base), 3) for k, v in mode_counter_major.items()
        },
        "major_theme_counts": dict(theme_counter_major),
        "major_mode_theme_top": top_mode_theme,
        "major_category_top": top_cats,
        "examples": {
            mode: [
                {
                    "id": c.id,
                    "image_path": c.image_path,
                    "gt_category_id": c.gt_category_id,
                    "gt_category_name": c.gt_category_name,
                    "final_score": c.final_score,
                    "hazard_detection_rate": c.hazard_detection_rate,
                    "quality_norm": c.quality_norm,
                    "theme_codes": c.theme_codes,
                    "missing_key_objects": c.missing_key_objects,
                    "reasoning_excerpt": reasoning_excerpt(c.reasoning),
                    "pred_description": c.pred_description,
                    "gt_description": c.gt_description,
                }
                for c in examples_by_mode.get(mode, [])
            ]
            for mode in sorted(examples_by_mode.keys())
        },
    }

    summary_json = out_dir / f"desc_failure_modes_{safe_model_name}_summary.json"
    summary_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    writeup_md = out_dir / f"desc_failure_modes_{safe_model_name}_writeup.md"
    writeup_md.write_text(
        render_writeup_md(model_folder=model_folder, summary=summary, examples_by_mode=examples_by_mode),
        encoding="utf-8",
    )

    if valid_excl_judge_error != (total_rows - judge_error_rows):
        raise RuntimeError("Sanity check failed: valid_judgments mismatch.")
    if major_failures_in_base != sum(mode_counter_major.values()):
        raise RuntimeError("Sanity check failed: major failure counter mismatch.")

    return summary


def render_writeup_md(*, model_folder: str, summary: Dict[str, Any], examples_by_mode: Dict[str, List[CaseRow]]) -> str:
    counts = summary["counts"]
    major_total = int(counts["major_failures_in_base"])
    base_total = int(counts["model_error_base_excl_conflict"])

    lines: List[str] = []
    lines.append(f"# Description Failure Modes — {model_folder}")
    lines.append("")
    lines.append(f"- Generated at: `{summary['generated_at']}`")
    lines.append("- Major failure cut: `HDR=0 OR Final<=0.5`")
    lines.append("")
    lines.append("## Overall")
    lines.append("")
    lines.append(
        f"- Total judgments rows: `{counts['total_judgments_rows']}`; "
        f"judge errors: `{counts['judge_error_rows']}`; "
        f"valid: `{counts['valid_judgments_excl_judge_error']}`"
    )
    lines.append(f"- Dataset conflicts (excluded from model errors): `{counts['dataset_conflict_rows_in_valid']}`")
    lines.append(f"- Model-error base (valid excl. conflicts): `{base_total}`")
    lines.append(f"- Major failures: `{major_total}` ({format_pct(major_total, base_total)})")
    lines.append("")
    lines.append("## Failure Mode Definitions (中文 + English tag)")
    lines.append("")
    for code in (
        "EMPTY_PRED",
        "FALSE_POSITIVE_SAFE",
        "FALSE_NEGATIVE_SAFE_CLAIM",
        "WRONG_HAZARD_HALLUCINATION",
        "MISS_KEY_ASPECTS",
        "LOW_SPECIFICITY",
    ):
        lines.append(f"- `{FAILURE_MODES[code]['en']}`：{FAILURE_MODES[code]['zh']}")
    lines.append("")
    lines.append("## Failure Mode Distribution (Major Failures)")
    lines.append("")
    lines.append("| Failure mode (EN) | 中文 | Count | % of major failures |")
    lines.append("|---|---:|---:|---:|")

    mode_counts = summary.get("major_failure_mode_counts", {})
    for code, n0 in sorted(mode_counts.items(), key=lambda kv: (-kv[1], kv[0])):
        if code not in FAILURE_MODES:
            continue
        n = int(n0)
        lines.append(
            f"| `{FAILURE_MODES[code]['en']}` | {FAILURE_MODES[code]['zh']} | {n} | {format_pct(n, major_total)} |"
        )

    lines.append("")
    lines.append("## Top Themes (Major Failures, multi-label)")
    lines.append("")
    theme_counts = summary.get("major_theme_counts", {})
    top_themes = sorted(theme_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:10]
    if top_themes:
        lines.append("| Theme | Count |")
        lines.append("|---|---:|")
        for t, n in top_themes:
            lines.append(f"| `{t}` | {int(n)} |")
    else:
        lines.append("- (No theme stats available)")

    lines.append("")
    lines.append("## Paper-Ready Summary Paragraph (中文，可直接粘贴)")
    lines.append("")
    lines.append(
        "在 Description 任务中，我们根据 GPT-4o 的逐样本 judgement，将主要失败样本定义为 `HDR=0` 或 `Final<=0.5`。"
        f"在剔除 judge 运行错误与标注冲突样本后，`{model_folder}` 的主要失败率为 "
        f"{format_pct(major_total, base_total)}（{major_total}/{base_total}）。"
        "从错误原因分布来看，主要失败集中在："
        "（1）无隐患场景的误报（FALSE_POSITIVE_SAFE）；"
        "（2）有隐患但模型宣称安全导致漏报（FALSE_NEGATIVE_SAFE_CLAIM）；"
        "（3）错检/跑偏（WRONG_HAZARD_HALLUCINATION）；"
        "以及（4）检测到隐患但遗漏关键要素或描述不具体（MISS_KEY_ASPECTS/LOW_SPECIFICITY）。"
    )
    lines.append("")
    lines.append("## Representative Examples (2–3 per failure mode)")
    lines.append("")

    for code in (
        "EMPTY_PRED",
        "FALSE_POSITIVE_SAFE",
        "FALSE_NEGATIVE_SAFE_CLAIM",
        "WRONG_HAZARD_HALLUCINATION",
        "MISS_KEY_ASPECTS",
        "LOW_SPECIFICITY",
    ):
        exs = examples_by_mode.get(code, [])
        if not exs:
            continue
        lines.append(f"### {FAILURE_MODES[code]['zh']} (`{FAILURE_MODES[code]['en']}`)")
        lines.append("")
        for c in exs[:3]:
            lines.append(
                f"- `id`: `{c.id}`; `image_path`: `{c.image_path}`; "
                f"`gt_category_id`: `{c.gt_category_id}` {c.gt_category_name}"
            )
            lines.append(f"  - Scores: HDR={c.hazard_detection_rate}, Q={c.quality_norm}, Final={c.final_score}")
            if c.theme_codes:
                lines.append(f"  - Themes: `{', '.join(c.theme_codes)}`")
            if c.missing_key_objects:
                cov = "" if c.coverage_ratio is None else f"{c.coverage_ratio:.3f}"
                lines.append(f"  - Missing key objects: `{', '.join(c.missing_key_objects)}` (coverage={cov})")
            lines.append(f"  - GT: {c.gt_description}")
            lines.append(f"  - Pred: {c.pred_description}")
            lines.append(f"  - Judge reasoning (excerpt): {reasoning_excerpt(c.reasoning)}")
        lines.append("")

    lines.append("## LaTeX Snippet (Failure mode distribution table)")
    lines.append("")
    lines.append("```latex")
    lines.append(r"\begin{tabular}{lrr}")
    lines.append(r"\hline")
    lines.append(r"Failure mode & Count & \% \\")
    lines.append(r"\hline")
    for code, n0 in sorted(mode_counts.items(), key=lambda kv: (-kv[1], kv[0])):
        if code not in FAILURE_MODES:
            continue
        n = int(n0)
        p = pct(n, major_total)
        lines.append(f"{FAILURE_MODES[code]['en']} & {n} & {p:.1f}\\% \\\\")
    lines.append(r"\hline")
    lines.append(r"\end{tabular}")
    lines.append("```")
    lines.append("")

    return "\n".join(lines)


def write_compare_outputs(out_dir: Path, summaries: List[Dict[str, Any]]) -> None:
    if len(summaries) < 2:
        return

    compare_csv = out_dir / "desc_failure_modes_compare_summary.csv"
    rows = []
    for s in summaries:
        c = s["counts"]
        rows.append(
            {
                "model_folder": s["model_folder"],
                "base": c["model_error_base_excl_conflict"],
                "major_failures": c["major_failures_in_base"],
                "major_failure_rate_pct": c["major_failure_rate_in_base_pct"],
            }
        )
    with compare_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    compare_md = out_dir / "desc_failure_modes_compare_writeup.md"
    lines: List[str] = []
    lines.append("# Description Failure Modes — Compare")
    lines.append("")
    lines.append(f"- Generated at: `{datetime.now().isoformat(timespec='seconds')}`")
    lines.append("- Major failure cut: `HDR=0 OR Final<=0.5` (excluding judge errors & dataset conflicts)")
    lines.append("")
    lines.append("## Overall (major failure rate)")
    lines.append("")
    lines.append("| Model | Base | Major failures | Major failure rate |")
    lines.append("|---|---:|---:|---:|")
    for s in summaries:
        c = s["counts"]
        lines.append(
            f"| `{s['model_folder']}` | {c['model_error_base_excl_conflict']} | "
            f"{c['major_failures_in_base']} | {c['major_failure_rate_in_base_pct']:.1f}% |"
        )
    lines.append("")
    lines.append("## Top Failure Modes (within major failures)")
    lines.append("")
    for s in summaries:
        mode_counts = s.get("major_failure_mode_counts", {})
        major_total = int(s["counts"]["major_failures_in_base"])
        top3 = sorted(mode_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:3]
        lines.append(f"### `{s['model_folder']}`")
        for code, n0 in top3:
            if code not in FAILURE_MODES:
                continue
            n = int(n0)
            lines.append(
                f"- `{FAILURE_MODES[code]['en']}`：{n} ({format_pct(n, major_total)}) — {FAILURE_MODES[code]['zh']}"
            )
        lines.append("")
    compare_md.write_text("\n".join(lines), encoding="utf-8")


def normalize_models_arg(models_arg: str) -> List[str]:
    items = []
    for raw in (models_arg or "").split(","):
        r = raw.strip()
        if not r:
            continue
        items.append(MODEL_ALIASES.get(r.lower(), r))
    if not items:
        items = ["kimi-k2.5"]

    out: List[str] = []
    seen = set()
    for m in items:
        if m not in seen:
            out.append(m)
            seen.add(m)
    return out


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Description failure mode analysis based on judgments.")
    p.add_argument(
        "--models",
        default="kimi-k2.5",
        help=(
            "Comma-separated model folders or aliases, e.g. "
            "`kimi-k2.5,Qwen3-VL-4B-Instruct` or `qwen3-4b-instruct`."
        ),
    )
    p.add_argument("--out-dir", default="analysis_outputs", help="Output directory.")
    p.add_argument(
        "--major-cut",
        default="hdr0_or_final_le_0_5",
        choices=["hdr0_or_final_le_0_5"],
        help="Major failure cut definition.",
    )
    return p


def main() -> int:
    _ensure_utf8_stdio()
    args = build_arg_parser().parse_args()

    out_dir = Path(args.out_dir)
    models = normalize_models_arg(args.models)
    summaries: List[Dict[str, Any]] = []
    for m in models:
        print(f"[INFO] Analyzing model folder: {m}")
        summaries.append(analyze_model(m, out_dir))
        print(f"[INFO] Done: {m}")

    write_compare_outputs(out_dir, summaries)
    print(f"[OK] Outputs written to: {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
