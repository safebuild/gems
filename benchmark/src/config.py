"""
Configuration and constants for SafeBuild_Bench
"""
import os
from pathlib import Path
from typing import Dict


# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent

# Data directory
DATA_DIR = PROJECT_ROOT / "data"

# Default data files
DEFAULT_MCQ_DATA = DATA_DIR / "unisafe_benchmark_golden.jsonl"
DEFAULT_DESC_DATA = DATA_DIR / "unisafe_benchmark_golden_nov.jsonl"


def load_category_mapping(category_file: str = None) -> Dict[str, str]:
    """
    Load category ID to name mapping from category.txt
    
    Args:
        category_file: Path to category.txt (default: data/category.txt)
        
    Returns:
        Dictionary mapping category ID to name
    """
    if category_file is None:
        category_file = DATA_DIR / "category.txt"
    
    category_map = {}
    
    if not os.path.exists(category_file):
        # Return default mapping if file not found
        return get_default_category_map()
    
    try:
        with open(category_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                # Format: "01 安全管理"
                parts = line.split(None, 1)
                if len(parts) == 2:
                    cat_id, cat_name = parts
                    category_map[cat_id] = cat_name
    except Exception as e:
        print(f"Warning: Failed to load category file: {e}")
        return get_default_category_map()
    
    return category_map


def get_default_category_map() -> Dict[str, str]:
    """
    Get default category mapping (fallback)
    
    Returns:
        Dictionary mapping category ID to name
    """
    return {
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
        "30": "Construction Tools and Equipment" 
    }


# System prompts
MCQ_SYSTEM_PROMPT = """You are a construction safety expert. Choose the best option letter that identifies the primary safety hazard shown in the image. Respond with ONLY the letter (A, B, C, or D), no explanation or reasoning needed."""

DESCRIPTION_SYSTEM_PROMPT = """You are a construction safety expert. Describe the construction safety hazard or confirm no hazard based only on the image. Be specific and concise."""

# LLM Judge prompt template
JUDGE_PROMPT_TEMPLATE = """You are evaluating the quality of a construction safety hazard description.

**Ground Truth Description:**
{gt_description}

**Predicted Description:**
{pred_description}

**Evaluation Criteria:**
The ground truth specifies these key aspects:
- Key objects: {key_objects}

**Your Task:**
Evaluate the predicted description on two dimensions:

1. **Hazard Detection Rate (0 or 1)**: 
   - Score 1 if the prediction correctly identifies whether a hazard exists (detected hazard when there is one, or correctly states no hazard when there isn't)
   - Score 0 if the prediction fails to detect the hazard or incorrectly claims a hazard when none exists

2. **Description Quality Score (1-5)**: 
   - 5: Excellent - Comprehensive, accurate, specific details about objects, violations, and context
   - 4: Good - Mostly accurate with clear description of key elements
   - 3: Fair - Identifies main issue but lacks detail or has minor inaccuracies
   - 2: Poor - Vague or contains significant inaccuracies
   - 1: Very Poor - Minimal useful information or mostly incorrect

**Output Format:**
You MUST return a valid JSON object with exactly these fields:
{{
  "hazard_detection_rate": <0 or 1>,
  "description_quality_score": <1-5>,
  "reasoning": "<brief explanation of your scoring>"
}}
"""


def get_default_data_path(task: str) -> Path:
    """
    Get default data path for a task
    
    Args:
        task: Task type ('mcq' or 'description')
        
    Returns:
        Path to default data file
    """
    if task == "mcq":
        return DEFAULT_MCQ_DATA
    else:
        return DEFAULT_DESC_DATA
