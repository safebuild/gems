"""
Evaluate model predictions for SafeBuild_Bench
"""
import argparse
import json
import logging
import threading
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from tqdm import tqdm

from config import PROJECT_ROOT, load_category_mapping, get_default_data_path
from utils.data_loader import load_jsonl, write_jsonl, load_benchmark_data
from utils.llm_judge import LLMJudge

logger = logging.getLogger(__name__)


def evaluate_mcq(
    predictions: List[Dict],
    ground_truths: Dict[str, Dict]
) -> Dict:
    """
    Evaluate MCQ predictions
    
    Args:
        predictions: List of prediction dictionaries
        ground_truths: Dictionary mapping id to ground truth
        
    Returns:
        Evaluation results dictionary
    """
    correct = 0
    total = 0
    category_stats = defaultdict(lambda: {"correct": 0, "total": 0})
    
    for pred in predictions:
        item_id = pred.get("id")
        pred_answer = pred.get("pred_answer")
        
        # Get ground truth
        gt = ground_truths.get(item_id)
        if not gt:
            continue
        
        gold_answer = gt.get("answer")
        category_id = gt.get("gt_category_id", "unknown")
        
        # If error or no prediction, count as incorrect
        if "error" in pred or pred_answer is None:
            is_correct = False
        else:
            # Check correctness
            is_correct = (pred_answer == gold_answer)
        
        if is_correct:
            correct += 1
            category_stats[category_id]["correct"] += 1
        
        total += 1
        category_stats[category_id]["total"] += 1
    
    # Calculate overall accuracy
    accuracy = correct / total if total > 0 else 0.0
    
    # Calculate per-category accuracy
    category_accuracy = {}
    for cat_id, stats in category_stats.items():
        cat_acc = stats["correct"] / stats["total"] if stats["total"] > 0 else 0.0
        category_accuracy[cat_id] = {
            "accuracy": round(cat_acc, 4),
            "correct": stats["correct"],
            "total": stats["total"]
        }
    
    # Sort by category ID
    category_accuracy = dict(sorted(category_accuracy.items()))
    
    # Calculate Macro-Recall (average of all category accuracies)
    category_accuracies = [stats["accuracy"] for stats in category_accuracy.values()]
    macro_recall = round(sum(category_accuracies) / len(category_accuracies), 4) if category_accuracies else 0.0
    
    return {
        "accuracy": round(accuracy, 4),
        "macro_recall": macro_recall,
        "correct": correct,
        "total": total,
        "category_accuracy": category_accuracy
    }


def _judge_single_item(pred: Dict, ground_truths: Dict[str, Dict], judge: LLMJudge) -> Dict:
    """
    Judge a single prediction item (helper for parallel processing)
    
    Args:
        pred: Prediction dictionary
        ground_truths: Dictionary mapping id to ground truth
        judge: LLMJudge instance
        
    Returns:
        Judgment result dictionary with id
    """
    item_id = pred.get("id")
    pred_desc = pred.get("pred_description", "")
    
    gt = ground_truths.get(item_id)
    if not gt:
        return {"id": item_id, "error": "Ground truth not found"}
    
    gt_desc = gt.get("gt_description", "")
    judge_criteria = gt.get("judge_criteria", {})
    
    judgment = judge.judge_description(pred_desc, gt_desc, judge_criteria)
    judgment["id"] = item_id
    return judgment


def evaluate_description(
    predictions: List[Dict],
    ground_truths: Dict[str, Dict],
    judge_model: str = "gpt-4o",
    max_workers: int = 4,
    judgments_output_file: Optional[str] = None,
    stats_output_file: Optional[str] = None,
    resume: bool = True
) -> Dict:
    """
    Evaluate description predictions using LLM-as-a-judge
    
    Args:
        predictions: List of prediction dictionaries
        ground_truths: Dictionary mapping id to ground truth
        judge_model: Model to use for judging
        max_workers: Number of parallel workers for judging (default: 4)
        judgments_output_file: Optional path to save judgments in real-time (JSONL format)
        stats_output_file: Optional path to save statistics in real-time (JSON format)
        resume: Whether to resume from existing judgments (default: True)
        
    Returns:
        Evaluation results dictionary
    """
    judge = LLMJudge(model=judge_model)
    
    # Ensure output directories exist
    if judgments_output_file:
        output_dir = Path(judgments_output_file).parent
        output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Ensured output directory exists: {output_dir}")
        logger.info(f"Judgments will be written to: {judgments_output_file}")
    
    if stats_output_file:
        stats_dir = Path(stats_output_file).parent
        stats_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Ensured stats directory exists: {stats_dir}")
        logger.info(f"Statistics will be written to: {stats_output_file}")
    
    # Load existing judgments if resume is enabled
    existing_judgment_ids = set()
    existing_judgments = []
    if resume and judgments_output_file and Path(judgments_output_file).exists():
        print(f"Resuming from existing judgments: {judgments_output_file}")
        existing_judgments = load_jsonl(judgments_output_file)
        for j in existing_judgments:
            if "id" in j:
                existing_judgment_ids.add(j["id"])  # Include all judgments (both success and error)
        print(f"Found {len(existing_judgment_ids)} existing judgments")
    
    # Separate predictions into valid (for judging) and error (for error judgment records)
    valid_preds = [
        pred for pred in predictions
        if "error" not in pred 
        and pred.get("pred_description")
        and pred.get("pred_description").strip()  # Ensure pred_description is not empty
        and pred.get("id") not in existing_judgment_ids
    ]
    
    # Create error judgment records for predictions with errors that haven't been judged
    # Include predictions with "error" field OR missing/empty pred_description
    error_preds = [
        pred for pred in predictions
        if pred.get("id") not in existing_judgment_ids
        and (
            "error" in pred
            or not pred.get("pred_description")
            or not pred.get("pred_description").strip()
        )
    ]
    
    # Add error judgment records immediately
    write_lock = threading.Lock()
    for error_pred in error_preds:
        # Determine error reason
        if "error" in error_pred:
            error_reason = f"Prediction has error: {error_pred.get('error', 'Unknown error')}"
        elif not error_pred.get("pred_description") or not error_pred.get("pred_description").strip():
            error_reason = "Prediction missing or empty pred_description"
        else:
            error_reason = "Unknown error"
        
        error_judgment = {
            "id": error_pred.get("id"),
            "error": True,
            "reasoning": error_reason,
            "hazard_detection_rate": 0,
            "description_quality_score": 0,
            "description_quality_score_norm": 0.0,
            "final_score": 0.0
        }
        existing_judgments.append(error_judgment)
        existing_judgment_ids.add(error_pred.get("id"))
        
        # Write error judgment immediately
        if judgments_output_file:
            error_id = error_pred.get("id")
            logger.info(f"Writing initial error judgment for item {error_id} to {judgments_output_file}")
            try:
                with write_lock:
                    write_jsonl(judgments_output_file, [error_judgment], mode="a")
                logger.info(f"Successfully wrote initial error judgment for item {error_id} to {judgments_output_file}")
            except Exception as write_exc:
                logger.error(f"Failed to write initial error judgment for item {error_id}: {str(write_exc)}", exc_info=True)
                raise
    
    if len(error_preds) > 0:
        print(f"Created {len(error_preds)} error judgment records for predictions with errors")
    
    if len(valid_preds) > 0:
        print(f"Judging {len(valid_preds)} descriptions using {judge_model} (workers={max_workers})...")
        logger.info(f"Judging {len(valid_preds)} descriptions using {judge_model}")
    else:
        total_judged = len(existing_judgment_ids)
        total_predictions = len(predictions)
        if total_judged < total_predictions:
            print(f"Found {total_judged} judgments, but {total_predictions} predictions. Missing {total_predictions - total_judged} judgments.")
        else:
            print(f"All {total_judged} descriptions already judged. Skipping judgment.")
        logger.info(f"All descriptions already judged. Skipping judgment.")
    
    # Statistics tracking for real-time updates
    # Initialize with existing judgments if resuming
    # Only count valid judgments (without error) for scoring statistics
    valid_judgments_count = sum(1 for j in existing_judgments if not j.get("error", False))
    total_errors_count = sum(1 for j in existing_judgments if j.get("error", False))
    final_score_sum = sum(j.get("final_score", 0.0) for j in existing_judgments if not j.get("error", False))
    hazard_rate_sum = sum(j.get("hazard_detection_rate", 0) for j in existing_judgments if not j.get("error", False))
    quality_norm_sum = sum(j.get("description_quality_score_norm", 0.0) for j in existing_judgments if not j.get("error", False))
    
    # Judge all predictions with parallel processing
    judgments = list(existing_judgments)  # Start with existing judgments
    
    # Only proceed if there are predictions to judge
    if len(valid_preds) > 0:
        if max_workers > 1 and len(valid_preds) > 1:
            # Use parallel processing
            logger.info(f"Starting parallel judging with {max_workers} workers for {len(valid_preds)} predictions")
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                logger.info("Submitting all judging tasks to executor...")
                future_to_pred = {
                    executor.submit(_judge_single_item, pred, ground_truths, judge): pred
                    for pred in valid_preds
                }
                logger.info(f"Submitted {len(future_to_pred)} tasks. Waiting for results...")
                
                logger.info("Starting to process completed futures...")
                for future in tqdm(as_completed(future_to_pred), total=len(valid_preds), desc="Judging"):
                    logger.debug(f"Got a completed future from as_completed()")
                    try:
                        pred = future_to_pred[future]
                        item_id = pred.get("id")
                        logger.info(f"Processing judgment result for item {item_id}...")
                        judgment = future.result()
                        logger.info(f"Got judgment result for item {item_id}, score={judgment.get('final_score', 0.0):.4f}")
                        judgments.append(judgment)
                        
                        # Real-time write judgment
                        if judgments_output_file:
                            logger.info(f"Writing judgment for item {item_id} to {judgments_output_file}")
                            try:
                                with write_lock:
                                    write_jsonl(judgments_output_file, [judgment], mode="a")
                                logger.info(f"Successfully wrote judgment for item {item_id} to {judgments_output_file}")
                            except Exception as write_exc:
                                logger.error(f"Failed to write judgment for item {item_id}: {str(write_exc)}", exc_info=True)
                                raise
                        
                        # Update statistics
                        if not judgment.get("error", False):
                            valid_judgments_count += 1
                            final_score_sum += judgment.get("final_score", 0.0)
                            hazard_rate_sum += judgment.get("hazard_detection_rate", 0)
                            quality_norm_sum += judgment.get("description_quality_score_norm", 0.0)
                        else:
                            total_errors_count += 1
                        
                        # Real-time update statistics file
                        # Calculate total including error judgments (error judgments contribute 0 to score)
                        current_total_all = valid_judgments_count + total_errors_count
                        if stats_output_file and current_total_all > 0:
                            current_stats = {
                                "final_score": round(final_score_sum / current_total_all, 4),  # Include errors (score=0) in denominator
                                "total_samples": valid_judgments_count,
                                "total_errors": total_errors_count,
                                "total_judgments": current_total_all,
                                "score_breakdown": {
                                    "hazard_detection_rate": round(hazard_rate_sum / current_total_all, 4),  # Include errors (score=0) in denominator
                                    "description_quality_score_norm": round(quality_norm_sum / current_total_all, 4)  # Include errors (score=0) in denominator
                                }
                            }
                            with write_lock:
                                with open(stats_output_file, "w", encoding="utf-8") as f:
                                    json.dump(current_stats, f, indent=2, ensure_ascii=False)
                        
                        logger.info(f"Judged item {judgment.get('id')} (score={judgment.get('final_score', 0.0):.4f})")
                    
                    except Exception as e:
                        pred = future_to_pred[future]
                        error_judgment = {
                            "id": pred.get("id"),
                            "error": True,
                            "reasoning": f"Error during judging: {str(e)}"
                        }
                        judgments.append(error_judgment)
                        total_errors_count += 1
                        
                        # Real-time write error judgment
                        if judgments_output_file:
                            logger.info(f"Writing error judgment for item {pred.get('id')} to {judgments_output_file}")
                            try:
                                with write_lock:
                                    write_jsonl(judgments_output_file, [error_judgment], mode="a")
                                logger.info(f"Successfully wrote error judgment for item {pred.get('id')} to {judgments_output_file}")
                            except Exception as write_exc:
                                logger.error(f"Failed to write error judgment for item {pred.get('id')}: {str(write_exc)}", exc_info=True)
                                raise
                        
                        logger.error(f"Error judging item {pred.get('id')}: {str(e)}")
        else:  # Sequential processing
            # Sequential processing for small batches or single worker
            for pred in tqdm(valid_preds, desc="Judging"):
                item_id = pred.get("id")
                logger.info(f"Processing judgment for item {item_id}...")
                judgment = _judge_single_item(pred, ground_truths, judge)
                logger.info(f"Got judgment result for item {item_id}, score={judgment.get('final_score', 0.0):.4f}")
                judgments.append(judgment)
                
                # Real-time write judgment
                if judgments_output_file:
                    logger.info(f"Writing judgment for item {item_id} to {judgments_output_file}")
                    try:
                        write_jsonl(judgments_output_file, [judgment], mode="a")
                        logger.info(f"Successfully wrote judgment for item {item_id} to {judgments_output_file}")
                    except Exception as write_exc:
                        logger.error(f"Failed to write judgment for item {item_id}: {str(write_exc)}", exc_info=True)
                        raise
                
                # Update statistics
                if not judgment.get("error", False):
                    valid_judgments_count += 1
                    final_score_sum += judgment.get("final_score", 0.0)
                    hazard_rate_sum += judgment.get("hazard_detection_rate", 0)
                    quality_norm_sum += judgment.get("description_quality_score_norm", 0.0)
                else:
                    total_errors_count += 1
                
                # Real-time update statistics file
                # Calculate total including error judgments (error judgments contribute 0 to score)
                current_total_all = valid_judgments_count + total_errors_count
                if stats_output_file and current_total_all > 0:
                    current_stats = {
                        "final_score": round(final_score_sum / current_total_all, 4),  # Include errors (score=0) in denominator
                        "total_samples": valid_judgments_count,
                        "total_errors": total_errors_count,
                        "total_judgments": current_total_all,
                        "score_breakdown": {
                            "hazard_detection_rate": round(hazard_rate_sum / current_total_all, 4),  # Include errors (score=0) in denominator
                            "description_quality_score_norm": round(quality_norm_sum / current_total_all, 4)  # Include errors (score=0) in denominator
                        }
                    }
                    with open(stats_output_file, "w", encoding="utf-8") as f:
                        json.dump(current_stats, f, indent=2, ensure_ascii=False)
                
                logger.info(f"Judged item {judgment.get('id')} (score={judgment.get('final_score', 0.0):.4f})")
    
    # Calculate final statistics
    # Filter out judgments with errors for scoring
    valid_judgments = [j for j in judgments if not j.get("error", False)]
    error_judgments = [j for j in judgments if j.get("error", False)]
    total_valid = len(valid_judgments)
    total_errors = len(error_judgments)  # Recalculate from final judgments list
    total_all = len(judgments)  # Total including error judgments
    
    # Calculate scores: error judgments contribute 0 to the sum, but are included in denominator
    # final_score_sum already contains only valid judgments' scores
    # So: average = (valid_scores_sum + 0 * total_errors) / total_all = valid_scores_sum / total_all
    if total_all == 0:
        final_score_avg = 0.0
        hazard_rate_avg = 0.0
        quality_norm_avg = 0.0
    else:
        final_score_avg = round(final_score_sum / total_all, 4)  # Include error judgments (score=0) in denominator
        hazard_rate_avg = round(hazard_rate_sum / total_all, 4)  # Include error judgments (score=0) in denominator
        quality_norm_avg = round(quality_norm_sum / total_all, 4)  # Include error judgments (score=0) in denominator
    
    final_results = {
        "final_score": final_score_avg,
        "total_samples": total_valid,  # Valid judgments count
        "total_errors": total_errors,  # Error judgments count (including error_judgment, score=0)
        "total_judgments": total_all,  # Total judgments (valid + error)
        "score_breakdown": {
            "hazard_detection_rate": hazard_rate_avg,
            "description_quality_score_norm": quality_norm_avg
        },
        "samples": judgments
    }
    
    # Final update to statistics file
    if stats_output_file:
        with open(stats_output_file, "w", encoding="utf-8") as f:
            json.dump(final_results, f, indent=2, ensure_ascii=False)
    
    return final_results


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate model predictions for SafeBuild_Bench"
    )
    parser.add_argument(
        "--model",
        type=str,
        required=True,
        help="Model name (e.g., gpt-4o, Qwen3-VL-8B-Instruct). Auto-detects result file from model name and task."
    )
    parser.add_argument(
        "--result-file",
        type=str,
        default=None,
        help="Path to result file (e.g., result/gpt4o_run1/mcq.json). Overrides --model if specified."
    )
    parser.add_argument(
        "--task",
        type=str,
        choices=["mcq", "description"],
        default=None,
        help="Task type (auto-detect from filename if not specified)"
    )
    parser.add_argument(
        "--data",
        type=str,
        default=None,
        help="Path to ground truth data file (auto-detect from task type if not specified)"
    )
    parser.add_argument(
        "--judge-model",
        type=str,
        default="gpt-4o",
        help="Model for LLM-as-a-judge (default: gpt-4o, only for description task)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output path for scores (auto-generate if not specified)"
    )
    parser.add_argument(
        "--max-workers",
        type=int,
        default=4,
        help="Number of parallel workers for judging (default: 4, only for description task)"
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        default=True,
        help="Resume from existing judgments (default: True)"
    )
    parser.add_argument(
        "--no-resume",
        dest="resume",
        action="store_false",
        help="Disable resume from existing judgments"
    )
    
    args = parser.parse_args()
    
    # Setup logging to /log folder
    log_dir = PROJECT_ROOT / "log"
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Create log file with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"eval_{timestamp}.log"
    
    # Configure logging with both file and console handlers
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler()
        ]
    )
    logger.info(f"Logging to {log_file}")
    
    # Determine result file path
    if args.result_file:
        result_file_path = Path(args.result_file)
    elif args.model:
        # Auto-detect result file from model name and task
        if args.task is None:
            raise ValueError(
                "Task type must be specified when using --model. Use --task mcq or --task description"
            )
        result_file_path = PROJECT_ROOT / "result" / args.model / f"{args.task}.jsonl"
        logger.info(f"Auto-detecting result file from model '{args.model}' and task '{args.task}': {result_file_path}")
        print(f"Auto-detecting result file from model '{args.model}' and task '{args.task}': {result_file_path}")
    else:
        raise ValueError(
            "Either --model or --result-file must be specified"
        )
    
    # Determine task type if not specified
    if args.task is None:
        file_name_lower = result_file_path.name.lower()
        if "mcq" in file_name_lower:
            args.task = "mcq"
        elif "desc" in file_name_lower or "description" in file_name_lower:
            args.task = "description"
        else:
            raise ValueError(
                "Cannot auto-detect task type. Please specify --task mcq or --task description"
            )
    
    print(f"Evaluating {args.task} task...")
    
    # Load predictions
    print(f"Loading predictions from {result_file_path}...")
    if not result_file_path.exists():
        raise FileNotFoundError(f"Result file not found: {result_file_path}")
    
    predictions = load_jsonl(str(result_file_path))
    print(f"Loaded {len(predictions)} predictions")
    
    # Auto-detect data file if not specified
    if args.data is None:
        data_path = get_default_data_path(args.task)
        logger.info(f"Auto-detecting data file for task '{args.task}': {data_path}")
        print(f"Auto-detecting data file for task '{args.task}': {data_path}")
    else:
        data_path = Path(args.data)
    
    # Load ground truth (use load_benchmark_data to normalize description items)
    logger.info(f"Loading ground truth from {data_path}")
    print(f"Loading ground truth from {data_path}...")
    if not data_path.exists():
        raise FileNotFoundError(f"Data file not found: {data_path}")
    
    # Use load_benchmark_data to normalize description items (converts image_id to id)
    gt_data = load_benchmark_data(str(data_path), task_type=args.task)
    ground_truths = {item["id"]: item for item in gt_data}
    logger.info(f"Loaded {len(ground_truths)} ground truth items")
    print(f"Loaded {len(ground_truths)} ground truth items")
    
    # Extract model name from predictions
    model_name = predictions[0].get("model", "unknown") if predictions else "unknown"
    
    # Evaluate
    if args.task == "mcq":
        results = evaluate_mcq(predictions, ground_truths)
        results["task"] = "mcq"
        results["model"] = model_name
        
        # Load category names
        category_map = load_category_mapping()
        
        # Print results
        print("\n" + "=" * 60)
        print("MCQ Evaluation Results")
        print("=" * 60)
        print(f"Model: {model_name}")
        print(f"Overall Accuracy: {results['accuracy']:.2%} ({results['correct']}/{results['total']})")
        print("\nPer-Category Accuracy:")
        for cat_id, stats in results["category_accuracy"].items():
            cat_name = category_map.get(cat_id, cat_id)
            acc = stats["accuracy"]
            correct = stats["correct"]
            total = stats["total"]
            print(f"  {cat_id} ({cat_name}): {acc:.2%} ({correct}/{total})")
        
    else:  # description task
        # Determine output paths for real-time updates
        if args.output is None:
            save_name = result_file_path.parent.name
            task_suffix = "mcq" if args.task == "mcq" else "desc"
            
            # Organize scores by model name
            score_dir = PROJECT_ROOT / "score" / save_name
            score_dir.mkdir(parents=True, exist_ok=True)
            
            stats_output_path = score_dir / f"{task_suffix}_scores.json"
            judgments_output_path = score_dir / f"{task_suffix}_judgments.jsonl"
        else:
            stats_output_path = Path(args.output)
            stats_output_path.parent.mkdir(parents=True, exist_ok=True)
            # Create judgments file path based on stats output path
            judgments_output_path = stats_output_path.parent / f"{stats_output_path.stem}_judgments.jsonl"
        
        logger.info(f"Real-time judgments will be saved to: {judgments_output_path}")
        logger.info(f"Real-time statistics will be saved to: {stats_output_path}")
        
        results = evaluate_description(
            predictions, 
            ground_truths, 
            args.judge_model,
            max_workers=args.max_workers,
            judgments_output_file=str(judgments_output_path),
            stats_output_file=str(stats_output_path),
            resume=args.resume
        )
        results["task"] = "description"
        results["model"] = model_name
        results["judge_model"] = args.judge_model
        
        # Print results
        print("\n" + "=" * 60)
        print("Description Evaluation Results (LLM-as-a-judge)")
        print("=" * 60)
        print(f"Model: {model_name}")
        print(f"Judge Model: {args.judge_model}")
        print(f"Final Score: {results['final_score']:.4f} (0-1 scale)")
        print(f"Total Judgments: {results.get('total_judgments', results['total_samples'] + results.get('total_errors', 0))}")
        print(f"Valid Samples: {results['total_samples']}")
        if results.get('total_errors', 0) > 0:
            print(f"Error Judgments: {results['total_errors']}")
        print("\nScore Breakdown:")
        breakdown = results["score_breakdown"]
        print(f"  Hazard Detection Rate: {breakdown['hazard_detection_rate']:.4f} (0-1)")
        print(f"  Description Quality Score (normalized): {breakdown['description_quality_score_norm']:.4f} (0-1)")
        
        # For description task, results are already saved in real-time
        logger.info(f"Evaluation complete. Statistics saved to: {stats_output_path}")
        logger.info(f"Judgments saved to: {judgments_output_path}")
        print(f"\nResults saved to: {stats_output_path}")
        print(f"Judgments saved to: {judgments_output_path}")
    
    # Save results (only for MCQ task, description task already saved in real-time)
    if args.task == "mcq":
        # Determine output path
        if args.output is None:
            save_name = result_file_path.parent.name
            task_suffix = "mcq"
            
            # Organize scores by model name
            score_dir = PROJECT_ROOT / "score" / save_name
            score_dir.mkdir(parents=True, exist_ok=True)
            
            output_path = score_dir / f"{task_suffix}_scores.json"
        else:
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Reorder results to put macro_recall between accuracy and correct
        ordered_results = {}
        if "accuracy" in results:
            ordered_results["accuracy"] = results["accuracy"]
        if "macro_recall" in results:
            ordered_results["macro_recall"] = results["macro_recall"]
        if "correct" in results:
            ordered_results["correct"] = results["correct"]
        if "total" in results:
            ordered_results["total"] = results["total"]
        if "category_accuracy" in results:
            ordered_results["category_accuracy"] = results["category_accuracy"]
        if "task" in results:
            ordered_results["task"] = results["task"]
        if "model" in results:
            ordered_results["model"] = results["model"]
        
        # Save results
        logger.info(f"Saving evaluation results to {output_path}")
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(ordered_results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Evaluation complete. Results saved to: {output_path}")
        print(f"\nResults saved to: {output_path}")
    
    print("=" * 60)


if __name__ == "__main__":
    main()
