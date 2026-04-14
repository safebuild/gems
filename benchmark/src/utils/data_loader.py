"""Data loading and normalization helpers for SafeBuild_Bench."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional


def load_jsonl(path: str | Path) -> List[Dict[str, Any]]:
    """
    Load JSONL rows from disk.

    The public release mostly uses JSONL, but we also tolerate a plain JSON list
    so release consumers do not fail on small local conversions.
    """
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if file_path.suffix.lower() == ".json":
        with file_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            return [row for row in data if isinstance(row, dict)]
        if isinstance(data, dict):
            return [data]
        return []

    rows: List[Dict[str, Any]] = []
    with file_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(row, dict):
                rows.append(row)
    return rows


def write_jsonl(path: str | Path, rows: Iterable[Dict[str, Any]], mode: str = "a") -> None:
    """Write rows as JSONL."""
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with file_path.open(mode, encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def _first_nonempty(item: Dict[str, Any], keys: Iterable[str]) -> Optional[Any]:
    for key in keys:
        value = item.get(key)
        if value not in (None, "", [], {}):
            return value
    return None


def _pick_image_path(item: Dict[str, Any]) -> str:
    image_path = _first_nonempty(item, ("image_path", "orig_image_path", "boxed_image_path"))
    if isinstance(image_path, str):
        return image_path

    images = item.get("images")
    if isinstance(images, list) and images:
        first = images[0]
        if isinstance(first, str):
            return first
        if isinstance(first, dict):
            candidate = _first_nonempty(first, ("path", "image_path", "url"))
            if isinstance(candidate, str):
                return candidate
    return ""


def _derive_id(item: Dict[str, Any]) -> str:
    explicit_id = _first_nonempty(item, ("id", "sample_id", "uid", "image_id"))
    if explicit_id is not None:
        return str(explicit_id)

    image_path = _pick_image_path(item)
    if image_path:
        return Path(image_path).name

    raise ValueError("Unable to derive sample id from item")


def _normalize_description_item(item: Dict[str, Any]) -> Dict[str, Any]:
    """
    Normalize raw release rows into a benchmark-friendly schema.

    This function is intentionally conservative: it preserves existing fields and
    only fills the fields required by the public benchmark pipeline.
    """
    normalized = dict(item)

    normalized["id"] = _derive_id(item)

    image_path = _pick_image_path(item)
    if image_path:
        normalized["image_path"] = image_path

    if "gt_category_id" not in normalized and item.get("hazard_category"):
        normalized["gt_category_id"] = item.get("hazard_category")

    if "gt_description" not in normalized:
        fallback_desc = _first_nonempty(item, ("hazard_desc", "description", "caption"))
        if isinstance(fallback_desc, str):
            normalized["gt_description"] = fallback_desc

    judge_criteria = normalized.get("judge_criteria")
    if not isinstance(judge_criteria, dict):
        normalized["judge_criteria"] = {}

    if "task_type" not in normalized and normalized.get("gt_description"):
        normalized["task_type"] = "hazard_description"

    return normalized


def _is_mcq_item(item: Dict[str, Any]) -> bool:
    task_type = item.get("task_type")
    if isinstance(task_type, str) and task_type:
        return task_type in {"hazard_mcq", "mcq"}
    return isinstance(item.get("options"), dict) and item.get("answer") is not None


def _is_description_item(item: Dict[str, Any]) -> bool:
    task_type = item.get("task_type")
    if isinstance(task_type, str) and task_type:
        return task_type in {"hazard_description", "description"}
    return bool(item.get("gt_description") or item.get("hazard_desc"))


def load_benchmark_data(path: str | Path, task_type: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Load benchmark rows and normalize ids/image paths.

    Args:
        path: JSONL dataset path.
        task_type: Optional filter in {"mcq", "description"}.
    """
    rows = load_jsonl(path)
    normalized_rows = [_normalize_description_item(row) for row in rows]

    if task_type is None:
        return normalized_rows

    if task_type == "mcq":
        return [row for row in normalized_rows if _is_mcq_item(row)]

    if task_type == "description":
        return [row for row in normalized_rows if _is_description_item(row)]

    raise ValueError(f"Unsupported task_type: {task_type}")

