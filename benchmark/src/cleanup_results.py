"""
Clean up duplicate records in result files
Removes failed records for IDs that have success records
"""
import argparse
import json
from pathlib import Path

from config import PROJECT_ROOT
from utils.data_loader import load_jsonl, write_jsonl


def cleanup_result_file(result_file: Path, task: str):
    """Clean up duplicate records in a result file"""
    if not result_file.exists():
        print(f"File not found: {result_file}")
        return
    
    print(f"Cleaning up {result_file}...")
    existing_results = load_jsonl(str(result_file))
    original_count = len(existing_results)
    
    # Track IDs with success and failure records
    success_ids = set()
    failed_ids = set()
    id_to_best_record = {}
    
    # Process all records: keep success records, remove failed records for IDs that have success
    for r in existing_results:
        if "id" not in r:
            continue
        
        item_id = r["id"]
        is_success = False
        
        # Check if this is a successful result
        if task == "mcq":
            if "pred_answer" in r and "error" not in r:
                is_success = True
                success_ids.add(item_id)
            elif "error" in r:
                failed_ids.add(item_id)
        else:  # description task
            if "pred_description" in r and "error" not in r:
                is_success = True
                success_ids.add(item_id)
            elif "error" in r:
                failed_ids.add(item_id)
        
        # Keep records: success records always kept (overwrite failed records),
        # failed records only kept if no success record exists
        if is_success:
            # Success record: always keep (overwrite any previous failed record)
            id_to_best_record[item_id] = r
        elif item_id not in id_to_best_record:
            # Failed record: only keep if no success record exists yet
            id_to_best_record[item_id] = r
    
    # Build cleaned results
    cleaned_results = list(id_to_best_record.values())
    removed_count = original_count - len(cleaned_results)
    
    if removed_count > 0:
        print(f"  Removing {removed_count} duplicate records...")
        write_jsonl(str(result_file), cleaned_results, mode="w")
        print(f"  ✓ Cleaned: {original_count} -> {len(cleaned_results)} records")
    else:
        print(f"  ✓ No duplicates found ({original_count} records)")
    
    # Statistics
    retry_ids = failed_ids - success_ids
    print(f"  Success IDs: {len(success_ids)}")
    print(f"  Failed-only IDs (need retry): {len(retry_ids)}")
    print(f"  Total unique IDs: {len(id_to_best_record)}")


def main():
    parser = argparse.ArgumentParser(description="Clean up duplicate records in result files")
    parser.add_argument(
        "--model",
        type=str,
        required=True,
        help="Model name (e.g., gpt-4o, glm-4.5v)"
    )
    parser.add_argument(
        "--task",
        type=str,
        required=True,
        choices=["mcq", "description"],
        help="Task type"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Clean up all result files"
    )
    
    args = parser.parse_args()
    
    if args.all:
        # Clean up all result files
        result_dir = PROJECT_ROOT / "result"
        for model_dir in result_dir.iterdir():
            if model_dir.is_dir():
                result_file = model_dir / f"{args.task}.jsonl"
                if result_file.exists():
                    cleanup_result_file(result_file, args.task)
                    print()
    else:
        # Clean up specific model
        result_dir = PROJECT_ROOT / "result" / args.model
        result_file = result_dir / f"{args.task}.jsonl"
        cleanup_result_file(result_file, args.task)


if __name__ == "__main__":
    main()
