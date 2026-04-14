"""
Generate model predictions for SafeBuild_Bench
"""
import argparse
import json
import logging
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, Optional, Tuple

import litellm
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential
from tqdm import tqdm

# Try to import dashscope SDK for native API calls
try:
    import dashscope
    DASHSCOPE_AVAILABLE = True
except ImportError:
    DASHSCOPE_AVAILABLE = False
    dashscope = None

from config import (
    PROJECT_ROOT,
    get_default_data_path,
    MCQ_SYSTEM_PROMPT,
    DESCRIPTION_SYSTEM_PROMPT,
    load_category_mapping
)
from utils.data_loader import load_benchmark_data, load_jsonl, write_jsonl
from utils.image_utils import encode_image_base64, build_vision_messages


# Load environment variables
load_dotenv()

# Suppress litellm verbose logs
litellm.suppress_debug_info = True

DEFAULT_TIMEOUT_SEC = 60

logger = logging.getLogger(__name__)


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=60),
    reraise=True
)
def _call_dashscope_native(
    model: str,
    messages: list,
    temperature: float,
    max_tokens: int,
    timeout_sec: int
):
    """
    Call dashscope API directly to avoid LiteLLM bug with images
    """
    if not DASHSCOPE_AVAILABLE:
        raise ImportError("dashscope SDK not available. Install with: pip install dashscope")
    
    # Extract model name (remove dashscope/ prefix)
    model_name = model.replace("dashscope/", "")
    
    # Get API key from environment
    api_key = os.getenv("DASHSCOPE_API_KEY")
    if not api_key:
        raise ValueError("DASHSCOPE_API_KEY environment variable not set")
    
    # Set base URL if specified (for different regions)
    # Default: https://dashscope.aliyuncs.com/api/v1 (Beijing)
    # US: https://dashscope-us.aliyuncs.com/api/v1
    # Singapore: https://dashscope-intl.aliyuncs.com/api/v1
    base_url = os.getenv("DASHSCOPE_BASE_URL")
    if base_url:
        dashscope.base_http_api_url = base_url
    
    # Convert messages to dashscope format
    dashscope_messages = []
    system_prompt_text = None
    
    for msg in messages:
        role = msg.get("role")
        content = msg.get("content")
        
        if role == "system":
            system_prompt_text = content
            continue
        
        if role == "user":
            dashscope_content = []
            
            # Handle content which can be a list (for multimodal) or string
            if isinstance(content, list):
                for item in content:
                    if item.get("type") == "text":
                        text = item.get("text", "")
                        # Prepend system prompt if exists
                        if system_prompt_text and not dashscope_content:
                            text = f"{system_prompt_text}\n\n{text}"
                        dashscope_content.append({"text": text})
                    elif item.get("type") == "image_url":
                        image_url = item.get("image_url", {}).get("url", "")
                        # Extract base64 data if needed
                        if image_url.startswith("data:image"):
                            base64_data = image_url.split(",", 1)[1] if "," in image_url else image_url
                            dashscope_content.append({"image": f"data:image/jpeg;base64,{base64_data}"})
                        else:
                            dashscope_content.append({"image": image_url})
            else:
                # Plain text content
                text = str(content)
                if system_prompt_text:
                    text = f"{system_prompt_text}\n\n{text}"
                dashscope_content.append({"text": text})
            
            dashscope_messages.append({
                "role": "user",
                "content": dashscope_content
            })
    
    # Call dashscope API
    response = dashscope.MultiModalConversation.call(
        api_key=api_key,
        model=model_name,
        messages=dashscope_messages,
        temperature=temperature,
        max_tokens=max_tokens
    )
    
    # Check for errors
    if response.status_code != 200:
        raise Exception(f"Dashscope API error: {response.message} (code: {response.status_code})")
    
    # Extract response text according to official format: response.output.choices[0].message.content[0]["text"]
    if not response.output or not response.output.choices:
        raise ValueError(f"Empty response from dashscope")
    
    choice = response.output.choices[0]
    message_content = choice.message.content
    
    # Extract text from content list
    response_text = ""
    if isinstance(message_content, list):
        for item in message_content:
            if isinstance(item, dict) and "text" in item:
                response_text += item["text"]
    elif isinstance(message_content, str):
        response_text = message_content
    
    # Convert to litellm-like response format for compatibility
    class MockResponse:
        def __init__(self, text):
            class MockChoice:
                def __init__(self, text):
                    class MockMessage:
                        def __init__(self, text):
                            self.content = text
                    self.message = MockMessage(text)
                    self.finish_reason = "stop"
            self.choices = [MockChoice(text)]
            class MockUsage:
                pass
            self.usage = MockUsage()
    
    return MockResponse(response_text)


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=60),
    reraise=True
)
def _call_completion_with_retry(**kwargs):
    return litellm.completion(**kwargs)


def extract_answer(text: str, valid_options: set) -> Optional[str]:
    """
    Extract answer from model response for MCQ task
    Uses intelligent parsing to handle different output formats:
    - "A. xxx" format (answer at start)
    - "Answer: A" or "choice is A" format (explicit answer)
    - "Option A" format
    - Last valid option letter (fallback)
    
    Args:
        text: Model response text
        valid_options: Set of valid option letters (e.g., {'A', 'B', 'C', 'D'})
        
    Returns:
        Extracted answer letter or None
    """
    if not text:
        return None
    
    text_upper = text.upper()
    
    # Try JSON parsing first
    try:
        obj = json.loads(text)
        if isinstance(obj, dict):
            ans = obj.get("answer") or obj.get("choice")
            if isinstance(ans, str):
                ans = ans.strip().upper()
                if ans in valid_options:
                    return ans
    except json.JSONDecodeError:
        pass
    
    # Strategy 1: Look for explicit answer indicators first (e.g., "Answer: A", "choice is B")
    # This handles explicit answer statements and should take priority
    patterns = [
        r"answer\s*:?\s*([A-Z])\b",
        r"answer\s+is\s+([A-Z])\b",
        r"choice\s+is\s+([A-Z])\b",
        r"option\s+is\s+([A-Z])\b",
        r"best\s+choice\s+is\s+([A-Z])\b",
        r"best\s+option\s+is\s+([A-Z])\b",
        r"select\s+([A-Z])\b",
        r"choose\s+([A-Z])\b",
    ]
    for pattern in patterns:
        match = re.search(pattern, text_upper)
        if match and match.group(1) in valid_options:
            return match.group(1)
    
    # Strategy 2: Look for "Option X" or "(Option X)" format
    match = re.search(r"\(?option\s+([A-Z])\)?", text_upper)
    if match and match.group(1) in valid_options:
        return match.group(1)
    
    # Strategy 3: Look for "X." format at the start (e.g., "A. Construction Tools")
    # This handles gpt-4o style outputs, but only if no explicit answer found above
    # Only match if it's a single line or the first line (not a multi-line option list)
    lines = text_upper.strip().split('\n')
    if len(lines) == 1 or (len(lines) > 1 and not any(re.match(r"^\s*[A-Z]\.", line) for line in lines[1:])):
        # Single line or first line only, treat as answer
        match = re.match(r"^\s*([A-Z])\.", text_upper)
        if match and match.group(1) in valid_options:
            return match.group(1)
    
    # Strategy 4: Find last valid option letter (fallback for other formats)
    # This handles glm-4.5v style outputs like "Thus, the best choice is D."
    matches = re.findall(r"\b([A-Z])\b", text_upper)
    # Search from the end to find the last valid option
    for letter in reversed(matches):
        if letter in valid_options:
            return letter
    
    return None


def run_inference(
    item: Dict,
    model: str,
    task: str,
    temperature: float,
    max_tokens: int,
    image_max_side: int,
    image_quality: int,
    timeout_sec: int
) -> Tuple[str, Optional[str], float]:
    """
    Run inference on a single item
    
    Args:
        item: Data item
        model: Model name
        task: Task type ('mcq' or 'description')
        temperature: Temperature parameter
        max_tokens: Maximum tokens
        image_max_side: Maximum image side length
        image_quality: Image quality (0-100)
        timeout_sec: API timeout in seconds
        
    Returns:
        Tuple of (response_text, predicted_answer, latency)
    """
    # Get image path (handle both absolute and relative paths)
    image_path = item.get("image_path", "")
    if not os.path.isabs(image_path):
        # Try relative to data directory
        data_image_path = PROJECT_ROOT / "data" / image_path
        if data_image_path.exists():
            image_path = str(data_image_path)
    
    # Encode image with size limit
    # OpenAI API limit is 20MB for base64-encoded image
    # Base64 encoding increases size by ~33%, so we limit raw bytes to ~15MB
    # But to be safe, we'll check the base64 string size and compress if needed
    MAX_IMAGE_SIZE_BYTES = 20 * 1024 * 1024  # 20MB limit for base64 string
    MAX_RAW_BYTES = int(15 * 1024 * 1024)  # ~15MB raw bytes (will be ~20MB when base64 encoded)
    
    image_b64 = encode_image_base64(
        image_path,
        max_side=image_max_side,
        quality=image_quality,
        max_bytes=MAX_RAW_BYTES
    )
    
    if not image_b64:
        raise ValueError(f"Failed to load image: {image_path}")
    
    # Check if base64 string is too large (use len() for actual string size, not sys.getsizeof())
    base64_size = len(image_b64.encode('utf-8'))
    if base64_size > MAX_IMAGE_SIZE_BYTES:
        logger.warning(
            f"Image {image_path} base64 size ({base64_size / 1024 / 1024:.2f}MB) exceeds limit. "
            f"Attempting further compression..."
        )
        # Try more aggressive compression
        # Reduce quality and size more aggressively
        aggressive_quality = max(30, image_quality - 20)
        aggressive_max_side = image_max_side if image_max_side > 0 else 2048
        if image_max_side <= 0:
            aggressive_max_side = 2048  # Default max side if not set
        
        image_b64 = encode_image_base64(
            image_path,
            max_side=aggressive_max_side,
            quality=aggressive_quality,
            max_bytes=int(MAX_RAW_BYTES * 0.8)  # 80% of limit for safety
        )
        
        if not image_b64:
            raise ValueError(f"Failed to compress image: {image_path}")
        
        final_size = len(image_b64.encode('utf-8'))
        if final_size > MAX_IMAGE_SIZE_BYTES:
            raise ValueError(
                f"Image {image_path} still too large ({final_size / 1024 / 1024:.2f}MB) "
                f"after compression. Please check the image file."
            )
    
    # Build messages
    system_prompt = MCQ_SYSTEM_PROMPT if task == "mcq" else DESCRIPTION_SYSTEM_PROMPT
    messages = build_vision_messages(item, image_b64, task, system_prompt, model=model)
    
    # Some models (e.g., Moonshot via OpenAI-compatible API) only accept temperature=1
    # Check if this is a Moonshot/Kimi model and adjust temperature accordingly
    actual_temperature = temperature
    model_lower = model.lower()
    if "kimi" in model_lower or "moonshot" in model_lower:
        if temperature != 1.0:
            logger.warning(
                f"Model {model} only accepts temperature=1, adjusting from {temperature} to 1.0"
            )
            actual_temperature = 1.0
    
    # Call model - use native dashscope API for dashscope models to avoid LiteLLM bug
    start_time = time.time()
    try:
        if model.startswith("dashscope/"):
            # Use native dashscope API to avoid LiteLLM bug with images
            response = _call_dashscope_native(
                model=model,
                messages=messages,
                temperature=actual_temperature,
                max_tokens=max_tokens,
                timeout_sec=timeout_sec
            )
        else:
            # Use LiteLLM for other models
            response = _call_completion_with_retry(
                model=model,
                messages=messages,
                temperature=actual_temperature,
                max_tokens=max_tokens,
                timeout=timeout_sec
            )
        latency = time.time() - start_time
        
        # Extract response text
        if not response or not response.choices or len(response.choices) == 0:
            raise ValueError(f"Empty response from model: {response}")
        
        if not hasattr(response.choices[0], 'message') or not response.choices[0].message:
            raise ValueError(f"Invalid response structure: {response.choices[0]}")
        
        response_text = response.choices[0].message.content or ""
        
        # Check for Gemini reasoning mode issue: if finish_reason is 'length' and content is empty,
        # it might be because reasoning tokens consumed all available tokens
        finish_reason = response.choices[0].finish_reason if hasattr(response.choices[0], 'finish_reason') else None
        
        # Check usage details for reasoning tokens (Gemini 2.5 Pro specific)
        has_reasoning_tokens = False
        reasoning_tokens = 0
        text_tokens = 0
        if hasattr(response, 'usage') and response.usage:
            if hasattr(response.usage, 'completion_tokens_details') and response.usage.completion_tokens_details:
                if hasattr(response.usage.completion_tokens_details, 'reasoning_tokens'):
                    reasoning_tokens = response.usage.completion_tokens_details.reasoning_tokens or 0
                    if reasoning_tokens > 0:
                        has_reasoning_tokens = True
                if hasattr(response.usage.completion_tokens_details, 'text_tokens'):
                    text_tokens = response.usage.completion_tokens_details.text_tokens or 0
        
        # If content is empty and finish_reason is 'length', it's likely a token limit issue
        if not response_text and finish_reason == 'length':
            item_id = item.get("id")
            if has_reasoning_tokens and text_tokens == 0:
                logger.warning(
                    f"Empty response for item {item_id} due to token limit. "
                    f"Reasoning tokens: {reasoning_tokens}, Text tokens: {text_tokens}. "
                    f"Gemini 2.5 Pro used all tokens in reasoning phase. "
                    f"Consider increasing max_tokens (current: {max_tokens}) to at least {max_tokens * 2}"
                )
            else:
                logger.warning(
                    f"Empty response for item {item_id} with finish_reason='length'. "
                    f"Consider increasing max_tokens (current: {max_tokens})"
                )
        
        # Extract answer for MCQ task
        pred_answer = None
        if task == "mcq":
            valid_options = set(item.get("options", {}).keys())
            pred_answer = extract_answer(response_text, valid_options)
        
        return response_text, pred_answer, latency
        
    except Exception as e:
        latency = time.time() - start_time
        logger.exception(
            "Model inference failed (id=%s, model=%s, task=%s, latency=%.3f)",
            item.get("id"),
            model,
            task,
            latency
        )
        raise Exception(f"Model inference failed: {str(e)}")


def deduplicate_results(output_file: Path, task: str) -> int:
    """
    Deduplicate results file by keeping only the best record for each ID.
    For each ID:
    - If there are success records, keep the latest success record
    - If there are only failure records, keep the latest failure record
    
    Args:
        output_file: Path to the results file
        task: Task type ('mcq' or 'description')
        
    Returns:
        Number of duplicate records removed
    """
    if not output_file.exists():
        return 0
    
    # Load all results
    all_results = load_jsonl(str(output_file))
    original_count = len(all_results)
    
    if original_count == 0:
        return 0
    
    # Group records by ID and track their order (to keep latest)
    id_to_records = {}
    for idx, r in enumerate(all_results):
        if "id" not in r:
            continue
        item_id = r["id"]
        if item_id not in id_to_records:
            id_to_records[item_id] = []
        id_to_records[item_id].append((idx, r))
    
    # For each ID, determine the best record to keep
    id_to_best_record = {}
    
    for item_id, records in id_to_records.items():
        if len(records) == 1:
            # Only one record, keep it
            id_to_best_record[item_id] = records[0][1]
            continue
        
        # Multiple records - find the best one
        success_records = []
        failed_records = []
        
        for idx, r in records:
            is_success = False
            
            # Check if this is a successful result
            if task == "mcq":
                # Check if pred_answer exists, is not None/null, and raw_response is not empty
                pred_answer = r.get("pred_answer")
                raw_response = r.get("raw_response", "")
                if pred_answer is not None and raw_response and "error" not in r:
                    is_success = True
            else:  # description task
                # Check if pred_description exists and is not empty, and raw_response is not empty
                pred_description = r.get("pred_description", "")
                raw_response = r.get("raw_response", "")
                if pred_description and raw_response and "error" not in r:
                    is_success = True
            
            if is_success:
                success_records.append((idx, r))
            else:
                failed_records.append((idx, r))
        
        # Priority: success records > failed records
        # Among same type, keep the latest one (highest index)
        if success_records:
            # Keep the latest success record
            success_records.sort(key=lambda x: x[0], reverse=True)
            id_to_best_record[item_id] = success_records[0][1]
        elif failed_records:
            # Keep the latest failed record
            failed_records.sort(key=lambda x: x[0], reverse=True)
            id_to_best_record[item_id] = failed_records[0][1]
        else:
            # No valid records (shouldn't happen), keep the latest one
            records.sort(key=lambda x: x[0], reverse=True)
            id_to_best_record[item_id] = records[0][1]
    
    # Build deduplicated results
    deduplicated_results = list(id_to_best_record.values())
    removed_count = original_count - len(deduplicated_results)
    
    # Rewrite the file if duplicates were found
    if removed_count > 0:
        logger.info(f"Deduplicating results: removing {removed_count} duplicate records")
        write_jsonl(str(output_file), deduplicated_results, mode="w")
    
    return removed_count


def main():
    parser = argparse.ArgumentParser(
        description="Generate model predictions for SafeBuild_Bench"
    )
    parser.add_argument(
        "--model",
        type=str,
        required=True,
        help="Model name (e.g., gpt-4o, claude-3-5-sonnet-20241022)"
    )
    parser.add_argument(
        "--task",
        type=str,
        required=True,
        choices=["mcq", "description"],
        help="Task type"
    )
    parser.add_argument(
        "--save",
        type=str,
        required=True,
        help="Save folder name (e.g., gpt4o_run1)"
    )
    parser.add_argument(
        "--data",
        type=str,
        default=None,
        help="Path to data file (default: auto-select based on task)"
    )
    parser.add_argument(
        "--max-workers",
        type=int,
        default=4,
        help="Number of parallel workers (default: 4)"
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.2,
        help="Temperature parameter (default: 0.2)"
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=2048,
        help="Maximum tokens (default: 800)"
    )
    parser.add_argument(
        "--image-max-side",
        type=int,
        default=0,
        help="Maximum image side length (0 = no resize, default: 0)"
    )
    parser.add_argument(
        "--image-quality",
        type=int,
        default=85,
        help="Image quality 30-95 (default: 85)"
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=0,
        help="Limit number of samples (0 = all, default: 0)"
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=DEFAULT_TIMEOUT_SEC,
        help="API timeout in seconds (default: 60)"
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        default=True,
        help="Resume from existing results (default: True)"
    )
    parser.add_argument(
        "--no-resume",
        dest="resume",
        action="store_false",
        help="Disable resume from existing results"
    )
    
    args = parser.parse_args()
    
    # Setup logging to /log folder
    log_dir = PROJECT_ROOT / "log"
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Create log file with timestamp
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"generate_{args.model}_{args.task}_{timestamp}.log"
    
    # Ensure parent directory exists (in case model name contains '/')
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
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

    # Determine data file
    if args.data is None:
        data_path = get_default_data_path(args.task)
    else:
        data_path = Path(args.data)
    
    if not data_path.exists():
        raise FileNotFoundError(f"Data file not found: {data_path}")
    
    # Load data
    print(f"Loading data from {data_path}...")
    data = load_benchmark_data(str(data_path), args.task)
    
    if args.limit > 0:
        data = data[:args.limit]
    
    print(f"Loaded {len(data)} items")
    
    # Setup output path
    result_dir = PROJECT_ROOT / "result" / args.save
    result_dir.mkdir(parents=True, exist_ok=True)
    
    # Use .jsonl extension since we're writing JSONL format
    output_file = result_dir / f"{args.task}.jsonl"
    
    # Load existing results for resume
    existing_ids = set()
    if args.resume and output_file.exists():
        print(f"Resuming from {output_file}...")
        existing_results = load_jsonl(str(output_file))
        
        # Track IDs with success and failure records separately
        success_ids = set()
        failed_ids = set()
        id_to_best_record = {}  # Keep only the best record for each ID
        
        # Process all records: keep success records, remove failed records for IDs that have success
        original_count = len(existing_results)
        
        for r in existing_results:
            if "id" not in r:
                continue
                
            item_id = r["id"]
            is_success = False
            
            # Check if this is a successful result
            if args.task == "mcq":
                # Check if pred_answer exists, is not None/null, and raw_response is not empty
                pred_answer = r.get("pred_answer")
                raw_response = r.get("raw_response", "")
                if pred_answer is not None and raw_response and "error" not in r:
                    is_success = True
                    existing_ids.add(item_id)
                    success_ids.add(item_id)
                elif "error" in r or pred_answer is None or not raw_response:
                    failed_ids.add(item_id)
            else:  # description task
                # Check if pred_description exists and is not empty, and raw_response is not empty
                pred_description = r.get("pred_description", "")
                raw_response = r.get("raw_response", "")
                if pred_description and raw_response and "error" not in r:
                    is_success = True
                    existing_ids.add(item_id)
                    success_ids.add(item_id)
                elif "error" in r or not pred_description or not raw_response:
                    failed_ids.add(item_id)
            
            # Keep records: success records always kept (overwrite failed records), 
            # failed records only kept if no success record exists
            if is_success:
                # Success record: always keep (overwrite any previous failed record)
                id_to_best_record[item_id] = r
            elif item_id not in id_to_best_record:
                # Failed record: only keep if no success record exists yet
                id_to_best_record[item_id] = r
        
        # Build cleaned results: id_to_best_record already contains the best record for each ID
        # (success records for IDs that succeeded, failure records for IDs that only failed)
        cleaned_results = list(id_to_best_record.values())
        removed_count = original_count - len(cleaned_results)
        
        # Rewrite the result file with cleaned records if we removed any duplicates
        if removed_count > 0:
            print(f"Removing {removed_count} duplicate records (failed records for IDs that have success records)...")
            write_jsonl(str(output_file), cleaned_results, mode="w")
        
        print(f"Found {len(existing_ids)} successfully processed results")
        # Calculate IDs that only have failed records (no success) - these will be retried
        retry_ids = failed_ids - success_ids
        if len(retry_ids) > 0:
            print(f"Found {len(retry_ids)} failed results that will be retried")
        elif len(failed_ids) > 0:
            print(f"Found {len(failed_ids)} failed records, but all have success records (cleaned up)")
        
        # Track all IDs that exist in cleaned results (both success and failed-only)
        # This ensures we don't duplicate writes for IDs that already have records
        all_existing_ids = set(id_to_best_record.keys())
    else:
        all_existing_ids = set()
    
    # Filter data - only process items that haven't been successfully processed
    data_to_process = [item for item in data if item.get("id") not in existing_ids]
    
    if not data_to_process:
        print("All items already processed!")
        # Verify completeness
        if args.resume and output_file.exists():
            total_in_data = len(data)
            total_in_results = len(all_existing_ids)
            if total_in_data != total_in_results:
                print(f"WARNING: Data has {total_in_data} items, but results have {total_in_results} items!")
            else:
                print(f"Verified: All {total_in_data} items have records in results file.")
        return
    
    print(f"Processing {len(data_to_process)} items...")
    
    # Process data
    failed = 0
    processed = 0
    write_lock = threading.Lock()
    
    # Track which items we've written in THIS RUN to avoid duplicates
    # Start empty - we only track IDs written in this run, not from previous runs
    # This allows failed IDs to be retried and overwritten with success records
    written_ids = set()
    
    with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
        # Submit all tasks
        future_to_item = {}
        for item in data_to_process:
            future = executor.submit(
                run_inference,
                item,
                args.model,
                args.task,
                args.temperature,
                args.max_tokens,
                args.image_max_side,
                args.image_quality,
                args.timeout
            )
            future_to_item[future] = item
        
        # Process results with progress bar
        for future in tqdm(as_completed(future_to_item), total=len(future_to_item)):
            item = future_to_item[future]
            
            try:
                item_id = item.get("id")
                logger.info(f"Processing result for item {item_id}...")
                response_text, pred_answer, latency = future.result()
                logger.info(f"Got result for item {item_id}, latency={latency:.3f}s, response_length={len(response_text)}")
                
                # Build result
                result = {
                    "id": item.get("id"),
                    "model": args.model,
                    "task": args.task,
                    "latency_sec": round(latency, 3),
                    "raw_response": response_text
                }
                
                if args.task == "mcq":
                    result["pred_answer"] = pred_answer
                else:
                    result["pred_description"] = response_text
                
                # Real-time write: write each result immediately
                # Always write if item was scheduled for processing (not in existing_ids)
                # This allows overwriting failed records with success records
                with write_lock:
                    if item_id not in written_ids:
                        logger.info(f"Writing result for item {item_id} to {output_file}")
                        try:
                            write_jsonl(str(output_file), [result], mode="a")
                            written_ids.add(item_id)
                            logger.info(f"Successfully wrote result for item {item_id} to {output_file}")
                        except Exception as write_exc:
                            logger.error(f"Failed to write result for item {item_id}: {str(write_exc)}", exc_info=True)
                            raise
                    else:
                        logger.warning(f"Duplicate write attempt in same run for item {item_id} - this should not happen!")
                
                processed += 1
                logger.info(f"Processed item {item_id} (latency={latency:.3f}s)")
                
            except Exception as exc:
                failed += 1
                item_id = item.get("id")
                logger.exception(f"Exception processing item {item_id}: {str(exc)}")
                error_result = {
                    "id": item_id,
                    "model": args.model,
                    "task": args.task,
                    "error": str(exc)
                }
                
                # Real-time write: write error result immediately
                # Only write if we haven't written this ID yet in this run
                with write_lock:
                    if item_id not in written_ids:
                        logger.info(f"Writing error result for item {item_id} to {output_file}")
                        try:
                            write_jsonl(str(output_file), [error_result], mode="a")
                            written_ids.add(item_id)  # Track that we wrote this ID
                            logger.info(f"Successfully wrote error result for item {item_id} to {output_file}")
                        except Exception as write_exc:
                            logger.error(f"Failed to write error result for item {item_id}: {str(write_exc)}", exc_info=True)
                            raise
                    else:
                        logger.warning(f"Skipping duplicate error write for {item_id} - already written in this run")
                
                logger.error(f"Failed to process item {item_id}: {str(exc)}")
    
    # Print summary
    total = processed + failed
    summary = {
        "model": args.model,
        "task": args.task,
        "total_processed": processed,
        "failed": failed,
        "output_file": str(output_file)
    }
    
    print("\n" + "=" * 60)
    print("Generation Complete!")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print("=" * 60)
    
    # Always deduplicate results after generation (even if resume failed)
    if output_file.exists():
        print("\n" + "=" * 60)
        print("Deduplicating results...")
        print("=" * 60)
        try:
            removed_count = deduplicate_results(output_file, args.task)
            if removed_count > 0:
                print(f"✓ Removed {removed_count} duplicate records")
            else:
                print("✓ No duplicates found")
        except Exception as e:
            logger.error(f"Failed to deduplicate results: {str(e)}")
            print(f"Warning: Failed to deduplicate results: {str(e)}")
    
    # Verify completeness: check if all data items have records
    # Reload results after deduplication
    if output_file.exists():
        final_results = load_jsonl(str(output_file))
        final_ids = set()
        for r in final_results:
            if "id" in r:
                final_ids.add(r["id"])
        
        data_ids = {item.get("id") for item in data if item.get("id")}
        missing_ids = data_ids - final_ids
        
        if missing_ids:
            print(f"\nWARNING: {len(missing_ids)} items are missing from results!")
            print(f"  Data items: {len(data_ids)}")
            print(f"  Result items: {len(final_ids)}")
            print(f"  Missing IDs (first 10): {list(missing_ids)[:10]}")
        else:
            print(f"\n✓ Verified completeness: All {len(data_ids)} items have records in results file.")
            
        # Check for duplicates
        id_counts = {}
        for r in final_results:
            if "id" in r:
                item_id = r["id"]
                id_counts[item_id] = id_counts.get(item_id, 0) + 1
        
        duplicate_ids = [item_id for item_id, count in id_counts.items() if count > 1]
        if duplicate_ids:
            print(f"\nWARNING: {len(duplicate_ids)} IDs still have duplicate records after deduplication!")
            print(f"  First 5 duplicate IDs: {duplicate_ids[:5]}")
            print(f"  This should not happen. Please check the deduplication logic.")
        else:
            print(f"✓ Verified: No duplicate records found.")
    
    # Auto-evaluate MCQ task and generate score file
    if args.task == "mcq":
        print("\n" + "=" * 60)
        print("Auto-evaluating MCQ predictions...")
        print("=" * 60)
        
        try:
            # Import eval functions
            # Note: eval.py is in the same directory (src/), so we can import directly
            from eval import evaluate_mcq
            
            # Load predictions
            predictions = load_jsonl(str(output_file))
            
            # Load ground truth
            gt_data = load_benchmark_data(str(data_path), task_type="mcq")
            ground_truths = {item["id"]: item for item in gt_data}
            
            # Evaluate
            results = evaluate_mcq(predictions, ground_truths)
            results["task"] = "mcq"
            results["model"] = args.model
            
            # Load category names
            category_map = load_category_mapping()
            
            # Print results
            print("\n" + "=" * 60)
            print("MCQ Evaluation Results")
            print("=" * 60)
            print(f"Model: {args.model}")
            print(f"Overall Accuracy: {results['accuracy']:.2%} ({results['correct']}/{results['total']})")
            print("\nPer-Category Accuracy:")
            for cat_id, stats in results["category_accuracy"].items():
                cat_name = category_map.get(cat_id, cat_id)
                acc = stats["accuracy"]
                correct = stats["correct"]
                total = stats["total"]
                print(f"  {cat_id} ({cat_name}): {acc:.2%} ({correct}/{total})")
            
            # Save score file (organize by model name, same as eval.py)
            save_name = Path(args.save).name
            task_suffix = "mcq"
            
            # Organize scores by model name
            score_dir = PROJECT_ROOT / "score" / save_name
            score_dir.mkdir(parents=True, exist_ok=True)
            
            score_file = score_dir / f"{task_suffix}_scores.json"
            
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
            
            logger.info(f"Saving evaluation results to {score_file}")
            with open(score_file, "w", encoding="utf-8") as f:
                json.dump(ordered_results, f, indent=2, ensure_ascii=False)
            
            print(f"\nResults saved to: {score_file}")
            print("=" * 60)
            
        except Exception as e:
            logger.error(f"Failed to auto-evaluate MCQ predictions: {str(e)}")
            print(f"\nWarning: Failed to auto-evaluate MCQ predictions: {str(e)}")
            print("You can manually run eval.py to generate scores.")


if __name__ == "__main__":
    main()
