#!/usr/bin/env python3
"""Rewrite dataset image fields from private absolute paths to release-relative paths.

Usage:
    python rewrite_dataset_paths.py \
        --input ../benchmark/data/unisafe_benchmark_golden.jsonl \
        --output ../benchmark/data/unisafe_benchmark_golden.release.jsonl \
        --prefix images
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


PATH_KEY_TO_SUBDIR = {
    "image_path": "",
    "orig_image_path": "orig",
    "boxed_image_path": "boxed",
}
IMAGE_LIST_KEY_TO_SUBDIR = {
    "images": "",
}


def rewrite_path(raw_path: str, prefix: str, subdir: str = "") -> str:
    name = Path(raw_path).name
    base = Path(prefix)
    if subdir:
        base = base / subdir
    return str(base / name)


def rewrite_object(obj: object, prefix: str) -> tuple[object, int]:
    if isinstance(obj, list):
        total = 0
        rewritten = []
        for item in obj:
            new_item, count = rewrite_object(item, prefix)
            rewritten.append(new_item)
            total += count
        return rewritten, total

    if isinstance(obj, dict):
        total = 0
        rewritten = {}
        for key, value in obj.items():
            if key in PATH_KEY_TO_SUBDIR and isinstance(value, str) and value:
                rewritten[key] = rewrite_path(value, prefix, PATH_KEY_TO_SUBDIR[key])
                total += 1
            elif key in IMAGE_LIST_KEY_TO_SUBDIR and isinstance(value, list):
                subdir = IMAGE_LIST_KEY_TO_SUBDIR[key]
                new_list = []
                for item in value:
                    if isinstance(item, str) and item:
                        new_list.append(rewrite_path(item, prefix, subdir))
                        total += 1
                    else:
                        new_list.append(item)
                rewritten[key] = new_list
            else:
                new_value, count = rewrite_object(value, prefix)
                rewritten[key] = new_value
                total += count
        return rewritten, total

    return obj, 0


def process_jsonl(input_path: Path, output_path: Path, prefix: str) -> tuple[int, int]:
    row_count = 0
    change_count = 0
    with input_path.open("r", encoding="utf-8") as fin, output_path.open(
        "w", encoding="utf-8"
    ) as fout:
        for line in fin:
            row = json.loads(line)
            row, changes = rewrite_object(row, prefix)
            fout.write(json.dumps(row, ensure_ascii=False) + "\n")
            row_count += 1
            change_count += changes
    return row_count, change_count


def process_json(input_path: Path, output_path: Path, prefix: str) -> tuple[int, int]:
    with input_path.open("r", encoding="utf-8") as fin:
        obj = json.load(fin)
    obj, change_count = rewrite_object(obj, prefix)
    with output_path.open("w", encoding="utf-8") as fout:
        json.dump(obj, fout, ensure_ascii=False, indent=2)
        fout.write("\n")
    row_count = len(obj) if isinstance(obj, list) else 1
    return row_count, change_count


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Input JSONL file")
    parser.add_argument("--output", required=True, help="Output JSONL file")
    parser.add_argument(
        "--prefix",
        default="images",
        help="Relative release directory to prepend to each image filename",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if input_path.suffix == ".jsonl":
        row_count, change_count = process_jsonl(input_path, output_path, args.prefix)
    else:
        row_count, change_count = process_json(input_path, output_path, args.prefix)

    print(
        f"rewrote {row_count} records and {change_count} image paths -> {output_path}"
    )


if __name__ == "__main__":
    main()
