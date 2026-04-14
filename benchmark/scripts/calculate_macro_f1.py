#!/usr/bin/env python3
"""
计算 SafeBuild_Bench/score 目录下所有 mcq_scores.json 文件的 Macro-Recall
并将结果添加/更新到文件中
"""

import json
import os
from pathlib import Path


def calculate_macro_recall(data):
    """
    计算 Macro-Recall (所有类别准确率的宏平均)
    
    对于 MCQ 任务，Macro-Recall 是所有类别准确率的平均值
    """
    if "category_accuracy" not in data:
        print("  警告：没有找到 category_accuracy 字段")
        return None
    
    category_accuracy = data["category_accuracy"]
    accuracies = []
    
    for category, stats in category_accuracy.items():
        if "accuracy" in stats:
            accuracies.append(stats["accuracy"])
    
    if not accuracies:
        print("  警告：没有找到任何类别的准确率")
        return None
    
    # Macro-Recall = 所有类别准确率的平均值
    macro_recall = sum(accuracies) / len(accuracies)
    return macro_recall


def process_mcq_scores(score_dir):
    """
    处理 score 目录下的所有 mcq_scores.json 文件
    """
    score_path = Path(score_dir)
    
    if not score_path.exists():
        print(f"错误：目录不存在: {score_dir}")
        return
    
    # 查找所有的 mcq_scores.json 文件
    mcq_files = list(score_path.glob("*/mcq_scores.json"))
    
    if not mcq_files:
        print("没有找到任何 mcq_scores.json 文件")
        return
    
    print(f"找到 {len(mcq_files)} 个 mcq_scores.json 文件\n")
    
    for mcq_file in sorted(mcq_files):
        model_name = mcq_file.parent.name
        print(f"处理: {model_name}")
        
        try:
            # 读取 JSON 文件
            with open(mcq_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 计算 Macro-Recall
            macro_recall = calculate_macro_recall(data)
            
            if macro_recall is not None:
                # 保留4位小数
                macro_recall_rounded = round(macro_recall, 4)
                
                # 检查是否已经存在 macro_recall 字段
                old_value = None
                if "macro_recall" in data:
                    old_value = data["macro_recall"]
                    print(f"  旧的 macro_recall: {old_value:.4f}")
                elif "macro_f1" in data:
                    # 兼容旧的 macro_f1 字段
                    old_value = data["macro_f1"]
                    print(f"  找到旧的 macro_f1: {old_value:.4f}")
                
                print(f"  新的 macro_recall: {macro_recall_rounded:.4f}")
                if old_value is not None and abs(old_value - macro_recall_rounded) > 1e-4:
                    print(f"  ⚠️  值有差异！")
                
                # 重新组织数据，将 macro_recall 放在 accuracy 和 correct 之间
                ordered_data = {}
                
                # 按顺序添加字段
                if "accuracy" in data:
                    ordered_data["accuracy"] = data["accuracy"]
                
                # 添加 macro_recall（新位置：在 accuracy 和 correct 之间）
                ordered_data["macro_recall"] = macro_recall_rounded
                
                if "correct" in data:
                    ordered_data["correct"] = data["correct"]
                if "total" in data:
                    ordered_data["total"] = data["total"]
                if "category_accuracy" in data:
                    ordered_data["category_accuracy"] = data["category_accuracy"]
                if "task" in data:
                    ordered_data["task"] = data["task"]
                if "model" in data:
                    ordered_data["model"] = data["model"]
                
                # 写回文件
                with open(mcq_file, 'w', encoding='utf-8') as f:
                    json.dump(ordered_data, f, indent=2, ensure_ascii=False)
                
                print(f"  ✓ 已更新文件（macro_recall 保留4位小数，位置在 accuracy 和 correct 之间）")
            
        except Exception as e:
            print(f"  ✗ 错误: {e}")
        
        print()


def main():
    # 获取脚本所在目录
    script_dir = Path(__file__).parent
    score_dir = script_dir / "score"
    
    print("=" * 60)
    print("计算 MCQ Scores 的 Macro-Recall")
    print("=" * 60)
    print()
    
    process_mcq_scores(score_dir)
    
    print("=" * 60)
    print("处理完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
