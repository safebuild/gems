"""
Create mixed dataset from multiple sources for SafeBuild_Bench
Generates MCQ and Description tasks with English category labels
"""
import json
import logging
import random
import argparse
from pathlib import Path
from typing import Dict, List, Tuple
from collections import defaultdict

from config import PROJECT_ROOT, DATA_DIR
from utils.data_loader import load_jsonl, write_jsonl, _normalize_description_item

logger = logging.getLogger(__name__)

# English translation mapping for categories
CATEGORY_EN_MAP = {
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
    "27": "Site Management and Maintenance",  # Not in standard category.txt, found in nov data
    "29": "Confined Space",
    "30": "Construction Tools and Equipment" 
}


def load_category_confusion(confusion_file: str = None) -> Dict[str, List[str]]:
    """
    Load category confusion matrix from JSON file
    
    Args:
        confusion_file: Path to category_confusion.json
        
    Returns:
        Dictionary mapping category ID to list of confusion categories
    """
    if confusion_file is None:
        confusion_file = DATA_DIR / "category_confusion.json"
    
    try:
        with open(confusion_file, "r", encoding="utf-8") as f:
            confusion_map = json.load(f)
        return confusion_map
    except Exception as e:
        logger.error(f"Failed to load confusion file: {e}")
        return {}


def merge_data_sources(nov_file: str, golden_file: str) -> List[Dict]:
    """
    Merge data from two JSONL sources with deduplication
    
    Args:
        nov_file: Path to nov.jsonl (raw data with 821 items)
        golden_file: Path to golden.jsonl (processed data with 2508 items)
        
    Returns:
        List of merged and deduplicated data items
    """
    logger.info(f"Loading data from {nov_file}...")
    nov_data = load_jsonl(nov_file)
    logger.info(f"Loaded {len(nov_data)} items from nov file")
    
    logger.info(f"Loading data from {golden_file}...")
    golden_data = load_jsonl(golden_file)
    logger.info(f"Loaded {len(golden_data)} items from golden file")
    
    # Normalize nov data to have id and image_path fields
    # IMPORTANT: For nov data, use hazard_category instead of gt_category_id
    normalized_nov = []
    for item in nov_data:
        normalized = _normalize_description_item(item)
        # Use hazard_category as the ground truth for nov data
        if "hazard_category" in item:
            normalized["gt_category_id"] = item["hazard_category"]
        normalized_nov.append(normalized)
    
    # Normalize golden data as well to ensure image_path is correct
    # This fixes issues where boxed_image_path has wrong extension
    normalized_golden = []
    for item in golden_data:
        normalized = _normalize_description_item(item)
        normalized_golden.append(normalized)
    
    # Create a map using id as key for deduplication
    data_map = {}
    
    # First add golden data (now normalized)
    for item in normalized_golden:
        item_id = item.get("id")
        if item_id:
            data_map[item_id] = item
    
    # Then add nov data, only if not already present
    duplicates = 0
    for item in normalized_nov:
        item_id = item.get("id")
        if item_id:
            if item_id not in data_map:
                data_map[item_id] = item
            else:
                duplicates += 1
    
    logger.info(f"Found {duplicates} duplicate items")
    logger.info(f"Total unique items: {len(data_map)}")
    
    return list(data_map.values())


def generate_mcq_options(
    category_id: str,
    confusion_map: Dict[str, List[str]],
    category_en_map: Dict[str, str]
) -> Tuple[Dict[str, str], str]:
    """
    Generate 4-choice MCQ options with 1 correct answer and 3 confusion options
    
    Args:
        category_id: Correct category ID (e.g., "00")
        confusion_map: Confusion matrix mapping
        category_en_map: Category ID to English name mapping
        
    Returns:
        Tuple of (options dict with A/B/C/D keys, correct answer letter)
    """
    if category_id not in category_en_map:
        logger.warning(f"Unknown category_id: {category_id}")
        return {}, ""
    
    # Get correct answer
    correct_label = category_en_map[category_id]
    
    # Get confusion categories
    confusion_list = confusion_map.get(category_id, [])
    
    # If category not in confusion map (e.g., category 27), use similar categories
    if not confusion_list:
        # For unknown categories, use common confusion categories
        if category_id in ["27"]:
            # Category 27 is similar to 01 (Safety Management) and 02 (Civilized Construction)
            confusion_list = ["01", "02", "00", "30"]
        else:
            confusion_list = []
    
    # If not enough confusion options, use random categories
    available_confusion = [c for c in confusion_list if c in category_en_map]
    if len(available_confusion) < 3:
        # Add more random categories
        all_categories = list(category_en_map.keys())
        for cat in all_categories:
            if cat != category_id and cat not in available_confusion:
                available_confusion.append(cat)
            if len(available_confusion) >= 3:
                break
    
    # Sample 3 wrong options
    if len(available_confusion) >= 3:
        wrong_categories = random.sample(available_confusion, 3)
    else:
        wrong_categories = available_confusion
    
    # Build 4 options: 1 correct + 3 wrong
    all_options = [category_id] + wrong_categories
    random.shuffle(all_options)
    
    # Assign to A/B/C/D
    option_letters = ["A", "B", "C", "D"]
    options = {}
    correct_answer = ""
    
    for i, cat in enumerate(all_options[:4]):  # Ensure only 4 options
        letter = option_letters[i]
        options[letter] = category_en_map[cat]
        if cat == category_id:
            correct_answer = letter
    
    return options, correct_answer


def split_by_ratio(
    data: List[Dict],
    mcq_ratio: float = 2.0,
    desc_ratio: float = 1.0
) -> Tuple[List[Dict], List[Dict]]:
    """
    Split data into MCQ and Description tasks by ratio (default 2:1)
    Split is done per category to maintain balance
    
    Args:
        data: List of data items
        mcq_ratio: MCQ ratio (default 2.0)
        desc_ratio: Description ratio (default 1.0)
        
    Returns:
        Tuple of (mcq_data, description_data)
    """
    # Group by category
    category_groups = defaultdict(list)
    no_category = []
    
    for item in data:
        cat_id = item.get("gt_category_id", "")
        if cat_id:
            category_groups[cat_id].append(item)
        else:
            no_category.append(item)
    
    logger.info(f"Found {len(category_groups)} categories")
    logger.info(f"Found {len(no_category)} items without category")
    
    mcq_data = []
    desc_data = []
    
    # Split each category by ratio
    total_ratio = mcq_ratio + desc_ratio
    for cat_id, items in category_groups.items():
        # Shuffle to randomize
        random.shuffle(items)
        
        # Calculate split point
        mcq_count = int(len(items) * mcq_ratio / total_ratio)
        
        # Split
        cat_mcq = items[:mcq_count]
        cat_desc = items[mcq_count:]
        
        mcq_data.extend(cat_mcq)
        desc_data.extend(cat_desc)
        
        logger.info(f"Category {cat_id}: {len(items)} total, {len(cat_mcq)} MCQ, {len(cat_desc)} Desc")
    
    # Handle items without category (add to description)
    if no_category:
        desc_data.extend(no_category)
        logger.info(f"Added {len(no_category)} items without category to description")
    
    logger.info(f"Total: {len(mcq_data)} MCQ, {len(desc_data)} Description")
    
    return mcq_data, desc_data


def create_mcq_item(
    item: Dict,
    confusion_map: Dict[str, List[str]],
    category_en_map: Dict[str, str]
) -> Dict:
    """
    Create MCQ task item with English options
    
    Args:
        item: Source data item
        confusion_map: Confusion matrix
        category_en_map: Category translation map
        
    Returns:
        MCQ task item
    """
    category_id = item.get("gt_category_id", "00")
    
    # Generate options
    options, answer = generate_mcq_options(category_id, confusion_map, category_en_map)
    
    # Build MCQ item
    mcq_item = {
        "id": item.get("id"),
        "image_path": item.get("image_path"),
        "task_type": "hazard_mcq",
        "question": "Identify the primary construction safety hazard shown in the image.",
        "options": options,
        "answer": answer,
        "gt_category_id": category_id,
        "gt_description": item.get("gt_description", ""),
        "judge_criteria": item.get("judge_criteria", {})
    }
    
    return mcq_item


def create_description_item(item: Dict) -> Dict:
    """
    Create Description task item
    
    Args:
        item: Source data item
        
    Returns:
        Description task item
    """
    desc_item = {
        "id": item.get("id"),
        "image_path": item.get("image_path"),
        "task_type": "hazard_description",
        "gt_category_id": item.get("gt_category_id", "00"),
        "gt_description": item.get("gt_description", ""),
        "judge_criteria": item.get("judge_criteria", {})
    }
    
    return desc_item


def validate_data(mcq_data: List[Dict], desc_data: List[Dict]) -> Dict[str, any]:
    """
    Validate generated data and collect statistics
    
    Args:
        mcq_data: List of MCQ items
        desc_data: List of Description items
        
    Returns:
        Dictionary with validation results and statistics
    """
    stats = {
        "total_mcq": len(mcq_data),
        "total_desc": len(desc_data),
        "total": len(mcq_data) + len(desc_data),
        "ratio": round(len(mcq_data) / len(desc_data), 2) if desc_data else 0,
        "mcq_errors": [],
        "desc_errors": [],
        "category_distribution": defaultdict(lambda: {"mcq": 0, "desc": 0})
    }
    
    # Validate MCQ items
    for item in mcq_data:
        item_id = item.get("id", "unknown")
        
        # Check required fields
        if not item.get("options"):
            stats["mcq_errors"].append(f"{item_id}: Missing options")
        elif len(item.get("options", {})) != 4:
            stats["mcq_errors"].append(f"{item_id}: Should have 4 options, got {len(item['options'])}")
        
        if not item.get("answer"):
            stats["mcq_errors"].append(f"{item_id}: Missing answer")
        elif item.get("answer") not in item.get("options", {}):
            stats["mcq_errors"].append(f"{item_id}: Answer not in options")
        
        if not item.get("image_path"):
            stats["mcq_errors"].append(f"{item_id}: Missing image_path")
        
        # Collect category distribution
        cat_id = item.get("gt_category_id", "unknown")
        stats["category_distribution"][cat_id]["mcq"] += 1
    
    # Validate Description items
    for item in desc_data:
        item_id = item.get("id", "unknown")
        
        if not item.get("gt_description"):
            stats["desc_errors"].append(f"{item_id}: Missing gt_description")
        
        if not item.get("image_path"):
            stats["desc_errors"].append(f"{item_id}: Missing image_path")
        
        # Collect category distribution
        cat_id = item.get("gt_category_id", "unknown")
        stats["category_distribution"][cat_id]["desc"] += 1
    
    stats["mcq_valid"] = len(mcq_data) - len(stats["mcq_errors"])
    stats["desc_valid"] = len(desc_data) - len(stats["desc_errors"])
    
    return stats


def main():
    parser = argparse.ArgumentParser(
        description="Create mixed dataset with MCQ and Description tasks"
    )
    parser.add_argument(
        "--nov-file",
        type=str,
        default=None,
        help="Path to nov.jsonl file (default: data/unisafe_benchmark_golden_nov.jsonl)"
    )
    parser.add_argument(
        "--golden-file",
        type=str,
        default=None,
        help="Path to golden.jsonl file (default: data/unisafe_benchmark_golden.jsonl)"
    )
    parser.add_argument(
        "--confusion-file",
        type=str,
        default=None,
        help="Path to category_confusion.json (default: data/category_confusion.json)"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        help="Output directory (default: data/)"
    )
    parser.add_argument(
        "--mcq-ratio",
        type=float,
        default=2.0,
        help="MCQ ratio in split (default: 2.0)"
    )
    parser.add_argument(
        "--desc-ratio",
        type=float,
        default=1.0,
        help="Description ratio in split (default: 1.0)"
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed (default: 42)"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    )
    
    # Set random seed
    random.seed(args.seed)
    logger.info(f"Random seed set to {args.seed}")
    
    # Set default paths
    nov_file = args.nov_file or str(DATA_DIR / "unisafe_benchmark_golden_nov.jsonl")
    golden_file = args.golden_file or str(DATA_DIR / "unisafe_benchmark_golden.jsonl")
    confusion_file = args.confusion_file or str(DATA_DIR / "category_confusion.json")
    output_dir = Path(args.output_dir) if args.output_dir else DATA_DIR
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load confusion matrix
    logger.info("Loading confusion matrix...")
    confusion_map = load_category_confusion(confusion_file)
    logger.info(f"Loaded confusion matrix with {len(confusion_map)} categories")
    
    # Merge data sources
    logger.info("Merging data sources...")
    merged_data = merge_data_sources(nov_file, golden_file)
    logger.info(f"Merged data: {len(merged_data)} items")
    
    # Split by ratio
    logger.info(f"Splitting data by ratio {args.mcq_ratio}:{args.desc_ratio}...")
    mcq_raw, desc_raw = split_by_ratio(merged_data, args.mcq_ratio, args.desc_ratio)
    
    # Create MCQ items
    logger.info("Creating MCQ items...")
    mcq_data = []
    for item in mcq_raw:
        # Skip category 27
        if item.get("gt_category_id") == "27":
            continue
        mcq_item = create_mcq_item(item, confusion_map, CATEGORY_EN_MAP)
        mcq_data.append(mcq_item)
    
    # Create Description items
    logger.info("Creating Description items...")
    desc_data = []
    for item in desc_raw:
        # Skip category 27
        if item.get("gt_category_id") == "27":
            continue
        desc_item = create_description_item(item)
        desc_data.append(desc_item)
    
    # Shuffle both datasets to randomize order
    logger.info("Shuffling data to randomize order...")
    random.shuffle(mcq_data)
    random.shuffle(desc_data)
    
    # Validate data
    logger.info("Validating data...")
    stats = validate_data(mcq_data, desc_data)
    
    # Write output files
    mcq_output = output_dir / "SafeBuild_mixed_mcq.jsonl"
    desc_output = output_dir / "SafeBuild_mixed_description.jsonl"
    
    logger.info(f"Writing MCQ data to {mcq_output}...")
    write_jsonl(str(mcq_output), mcq_data, mode="w")
    
    logger.info(f"Writing Description data to {desc_output}...")
    write_jsonl(str(desc_output), desc_data, mode="w")
    
    # Print statistics
    print("\n" + "=" * 80)
    print("DATA GENERATION COMPLETE")
    print("=" * 80)
    print(f"\nOutput files:")
    print(f"  MCQ: {mcq_output}")
    print(f"  Description: {desc_output}")
    print(f"\nStatistics:")
    print(f"  Total items: {stats['total']}")
    print(f"  MCQ items: {stats['total_mcq']} (valid: {stats['mcq_valid']})")
    print(f"  Description items: {stats['total_desc']} (valid: {stats['desc_valid']})")
    print(f"  MCQ:Description ratio: {stats['ratio']}:1")
    
    if stats["mcq_errors"]:
        print(f"\n  MCQ errors: {len(stats['mcq_errors'])}")
        for err in stats["mcq_errors"][:5]:  # Show first 5
            print(f"    - {err}")
        if len(stats["mcq_errors"]) > 5:
            print(f"    ... and {len(stats['mcq_errors']) - 5} more")
    
    if stats["desc_errors"]:
        print(f"\n  Description errors: {len(stats['desc_errors'])}")
        for err in stats["desc_errors"][:5]:  # Show first 5
            print(f"    - {err}")
        if len(stats["desc_errors"]) > 5:
            print(f"    ... and {len(stats['desc_errors']) - 5} more")
    
    print(f"\nCategory distribution:")
    for cat_id in sorted(stats["category_distribution"].keys()):
        cat_stats = stats["category_distribution"][cat_id]
        cat_name = CATEGORY_EN_MAP.get(cat_id, "Unknown")
        print(f"  {cat_id} ({cat_name}): MCQ={cat_stats['mcq']}, Desc={cat_stats['desc']}")
    
    print("\n" + "=" * 80)
    
    logger.info("Done!")


if __name__ == "__main__":
    main()
