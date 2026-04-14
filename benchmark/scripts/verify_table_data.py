#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证表格数据的准确性
"""

import json
import os
import sys
from pathlib import Path

# 设置输出编码为UTF-8
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 表格中的数据
TABLE_DATA = {
    "Claude-Sonnet-4.5": {
        "accuracy": 48.3,
        "macro_recall": 56.2,
        "hazard_detection_rate": 64.4,
        "description_quality": 50.6,
        "overall": 54.9
    },
    "Gemini-3-Flash-Preview": {
        "accuracy": 55.8,
        "macro_recall": 65.8,
        "hazard_detection_rate": 67.6,
        "description_quality": 48.4,
        "overall": 59.4
    },
    "GPT-4o": {
        "accuracy": 34.3,
        "macro_recall": 43.8,
        "hazard_detection_rate": 66.5,
        "description_quality": 50.7,
        "overall": 48.8
    },
    "Kimi-K2.5": {
        "accuracy": 48.7,
        "macro_recall": 67.7,
        "hazard_detection_rate": 72.6,
        "description_quality": 53.7,
        "overall": 60.7
    },
    "Qwen3-VL-Plus": {
        "accuracy": 40.3,
        "macro_recall": 53.7,
        "hazard_detection_rate": 79.9,
        "description_quality": 62.5,
        "overall": 59.1
    },
    "Gemma-3-12B-IT": {
        "accuracy": 27.7,
        "macro_recall": 40.0,
        "hazard_detection_rate": 55.8,
        "description_quality": 40.5,
        "overall": 41.0
    },
    "GLM-4.5V": {
        "accuracy": 33.7,
        "macro_recall": 40.5,
        "hazard_detection_rate": 57.7,
        "description_quality": 37.2,
        "overall": 42.3
    },
    "GLM-4.6V": {
        "accuracy": 36.8,
        "macro_recall": 40.2,
        "hazard_detection_rate": 59.6,
        "description_quality": 39.3,
        "overall": 44.0
    },
    "InternVL3-8B": {
        "accuracy": 38.6,
        "macro_recall": 35.9,
        "hazard_detection_rate": 50.8,
        "description_quality": 38.6,
        "overall": 41.0
    },
    "LLaVA-1.5-7B-HF": {
        "accuracy": 25.3,
        "macro_recall": 29.8,
        "hazard_detection_rate": 38.2,
        "description_quality": 27.2,
        "overall": 30.1
    },
    "MiniCPM-V-4.5": {
        "accuracy": 33.9,
        "macro_recall": 43.5,
        "hazard_detection_rate": 45.9,
        "description_quality": 31.7,
        "overall": 38.7
    },
    "Qwen2.5-VL-7B-Instruct": {
        "accuracy": 36.7,
        "macro_recall": 36.1,
        "hazard_detection_rate": 57.2,
        "description_quality": 42.1,
        "overall": 43.0
    },
    "Qwen3-VL-4B-Instruct": {
        "accuracy": 33.8,
        "macro_recall": 42.6,
        "hazard_detection_rate": 55.8,
        "description_quality": 42.6,
        "overall": 43.7
    },
    "Qwen3-VL-8B-Instruct": {
        "accuracy": 35.5,
        "macro_recall": 40.1,
        "hazard_detection_rate": 42.2,
        "description_quality": 36.4,
        "overall": 38.6
    },
    "Qwen3-VL-235B-A22B-Instruct": {
        "accuracy": 40.6,
        "macro_recall": 51.6,
        "hazard_detection_rate": 62.1,
        "description_quality": 51.3,
        "overall": 51.4
    }
}

# 文件夹名称到模型名称的映射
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
    "qwen3-vl-235b-a22b-instruct": "Qwen3-VL-235B-A22B-Instruct"
}


def load_mcq_scores(folder_path):
    """加载MCQ评分数据"""
    mcq_file = folder_path / "mcq_scores.json"
    if not mcq_file.exists():
        return None
    with open(mcq_file, "r", encoding="utf-8") as f:
        return json.load(f)


def load_desc_scores(folder_path):
    """加载描述评分数据"""
    desc_file = folder_path / "desc_scores.json"
    if not desc_file.exists():
        return None
    with open(desc_file, "r", encoding="utf-8") as f:
        return json.load(f)


def calculate_overall(accuracy, macro_recall, hazard_detection_rate, description_quality):
    """
    计算Overall分数
    Overall = (Hazard Identification的平均值 + Hazard Description的平均值) / 2
    其中：
    - Hazard Identification = (Accuracy + Macro-Recall) / 2
    - Hazard Description = (Hazard Detection Rate + Description Quality) / 2
    """
    hazard_identification_avg = (accuracy + macro_recall) / 2
    hazard_description_avg = (hazard_detection_rate + description_quality) / 2
    overall = (hazard_identification_avg + hazard_description_avg) / 2
    return overall


def verify_model(folder_name, model_name):
    """验证单个模型的数据"""
    score_dir = Path("score") / folder_name
    
    if not score_dir.exists():
        print(f"[ERROR] {model_name}: 文件夹不存在")
        return False
    
    mcq_data = load_mcq_scores(score_dir)
    desc_data = load_desc_scores(score_dir)
    
    if mcq_data is None:
        print(f"[ERROR] {model_name}: 缺少 mcq_scores.json")
        return False
    
    if desc_data is None:
        print(f"[ERROR] {model_name}: 缺少 desc_scores.json")
        return False
    
    # 从数据文件中读取实际值
    actual_accuracy = mcq_data.get("accuracy", 0) * 100
    actual_macro_recall = mcq_data.get("macro_recall", 0) * 100
    actual_hazard_detection_rate = desc_data.get("score_breakdown", {}).get("hazard_detection_rate", 0) * 100
    actual_description_quality = desc_data.get("score_breakdown", {}).get("description_quality_score_norm", 0) * 100
    
    # 从表格中读取期望值
    expected = TABLE_DATA.get(model_name, {})
    expected_accuracy = expected.get("accuracy", 0)
    expected_macro_recall = expected.get("macro_recall", 0)
    expected_hazard_detection_rate = expected.get("hazard_detection_rate", 0)
    expected_description_quality = expected.get("description_quality", 0)
    expected_overall = expected.get("overall", 0)
    
    # 计算实际的Overall
    actual_overall = calculate_overall(
        actual_accuracy,
        actual_macro_recall,
        actual_hazard_detection_rate,
        actual_description_quality
    )
    
    # 验证每个指标（允许0.1的误差）
    errors = []
    warnings = []
    
    def check_value(actual, expected, name, tolerance=0.1):
        diff = abs(actual - expected)
        if diff > tolerance:
            errors.append(f"{name}: 实际值={actual:.2f}, 表格值={expected:.1f}, 差异={diff:.2f}")
        elif diff > 0.05:
            warnings.append(f"{name}: 实际值={actual:.2f}, 表格值={expected:.1f}, 差异={diff:.2f}")
    
    check_value(actual_accuracy, expected_accuracy, "Accuracy")
    check_value(actual_macro_recall, expected_macro_recall, "Macro-Recall")
    check_value(actual_hazard_detection_rate, expected_hazard_detection_rate, "Hazard Detection Rate")
    check_value(actual_description_quality, expected_description_quality, "Description Quality")
    check_value(actual_overall, expected_overall, "Overall")
    
    # 打印结果
    if errors:
        print(f"\n[ERROR] {model_name}:")
        for error in errors:
            print(f"   {error}")
        return False
    elif warnings:
        print(f"\n[WARNING] {model_name} (有轻微差异):")
        print(f"   Accuracy: {actual_accuracy:.2f} (表格: {expected_accuracy:.1f})")
        print(f"   Macro-Recall: {actual_macro_recall:.2f} (表格: {expected_macro_recall:.1f})")
        print(f"   Hazard Detection Rate: {actual_hazard_detection_rate:.2f} (表格: {expected_hazard_detection_rate:.1f})")
        print(f"   Description Quality: {actual_description_quality:.2f} (表格: {expected_description_quality:.1f})")
        print(f"   Overall: {actual_overall:.2f} (表格: {expected_overall:.1f})")
        for warning in warnings:
            print(f"   [WARNING] {warning}")
        return True
    else:
        print(f"[OK] {model_name}: 所有数据匹配")
        return True


def main():
    """主函数"""
    print("开始验证表格数据...\n")
    
    score_dir = Path("score")
    if not score_dir.exists():
        print("❌ score文件夹不存在")
        return
    
    all_passed = True
    
    for folder_name, model_name in FOLDER_TO_MODEL.items():
        if not verify_model(folder_name, model_name):
            all_passed = False
    
    print("\n" + "="*60)
    if all_passed:
        print("[SUCCESS] 所有模型的数据验证通过！")
    else:
        print("[ERROR] 部分模型的数据存在问题，请检查上述错误信息")


if __name__ == "__main__":
    main()
