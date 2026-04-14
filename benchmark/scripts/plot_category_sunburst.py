#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
绘制SafeBuild类别分布旭日图
"""

import json
import sys
from pathlib import Path
from collections import OrderedDict, Counter

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from plot import plot_sunburst
import matplotlib.pyplot as plt
import seaborn as sns

# 设置输出编码为UTF-8
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


# ==============================
# 类别归类和缩写定义
# ==============================

# 大类定义（中英文）
CATEGORY_GROUPS = {
    "No Hazard": {
        "name_zh": "无隐患",
        "categories": ["00"]  # 356 (16.2%)
    },
    "Site Management": {
        "name_zh": "现场管理",
        "categories": ["01", "02"]  # 1002 (45.5%)
    },
    "Elevation Work": {
        "name_zh": "高空作业",
        "categories": ["03", "04", "06", "08", "09", "10", "20"]  # 398 (18.1%)
    },
    "Facilities": {
        "name_zh": "设施设备",
        "categories": ["21", "23", "24", "25", "26", "30"]  # 383 (17.4%)
    },
    "Others": {
        "name_zh": "专项工程",
        "categories": ["12", "22", "29"]  # 61 (2.8%)
    }
}

# 类别缩写定义
CATEGORY_ABBREVIATIONS = {
    "00": "NH",      # No Hazard
    "01": "SM",      # Safety Management
    "02": "CC",      # Civilized Construction
    "03": "TC",      # Tube and Coupler Scaffold
    "04": "PF",      # Portal Frame Scaffold
    "06": "RL",      # Ring-Lock Scaffold
    "08": "CA",      # Cantilever Scaffold
    "09": "AS",      # Attached Self-climbing Scaffold
    "10": "SW",      # Suspended Working Platform
    "12": "FP",      # Foundation Pit
    "15": "UE",      # Underground Excavation
    "20": "WH",      # Working at Heights
    "21": "TE",      # Temporary Electrical
    "22": "SS",      # Steel Structure
    "23": "MH",      # Material Hoist
    "24": "CH",      # Construction Hoist
    "25": "TC",      # Tower Crane
    "26": "HO",      # Hoisting Operations
    "29": "CS",      # Confined Space
    "30": "TL"       # Tools and Equipment
}

# 类别完整名称（英文）
CATEGORY_NAMES_EN = {
    "00": "No Hazard",  # No Hazard
    "01": "Safety Management",  # Safety Management
    "02": "Civilized Construction",  # Civilized Construction
    "03": "Tube and Coupler",  # Tube and Coupler Scaffold
    "04": "Portal Frame Scaffold",  # Portal Frame Scaffold
    "06": "Ring-Lock Scaffold",  # Ring-Lock Scaffold
    "08": "Cantilever Scaffold",  # Cantilever Scaffold
    "09": "Attached Self-climbing Scaffold",  # Attached Self-climbing Scaffold
    "10": "Suspended Working Platform",  # Suspended Working Platform
    "12": "Foundation Pit",  # Foundation Pit
    "15": "Underground Excavation",  # Underground Excavation
    "20": "Working at Heights",  # Working at Heights
    "21": "Temporary Electrical",  # Temporary Electrical
    "22": "Steel Structure",  # Steel Structure
    "23": "Material Hoist",  # Material Hoist
    "24": "Construction Hoist",  # Construction Hoist
    "25": "Tower Crane",  # Tower Crane
    "26": "Hoisting Operations",  # Hoisting Operations
    "29": "Confined Space",  # Confined Space
    "30": "Tools and Equipment",  # Tools and Equipment
}

# 类别完整名称（中文）
CATEGORY_NAMES_ZH = {
    "00": "无隐患",
    "01": "安全管理类",
    "02": "文明施工类",
    "03": "扣件式钢管脚手架",
    "04": "门式钢管脚手架",
    "06": "承插型盘扣式钢管脚手架",
    "08": "悬挑式脚手架",
    "09": "附着式升降脚手架",
    "10": "高处作业吊篮",
    "12": "基坑工程",
    "15": "暗挖工程",
    "20": "高处作业",
    "21": "施工用电",
    "22": "钢结构施工",
    "23": "物料提升机",
    "24": "施工升降机",
    "25": "塔式起重机",
    "26": "起重吊装",
    "29": "有限空间",
    "30": "施工机具"
}


def load_category_stats(data_file):
    """
    加载数据文件并统计各类别的样本数量
    
    Args:
        data_file: JSONL数据文件路径
        
    Returns:
        Counter对象，key为category_id，value为样本数量
    """
    category_counter = Counter()
    
    with open(data_file, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            data = json.loads(line)
            cat_id = data.get('gt_category_id', '')
            if cat_id:
                category_counter[cat_id] += 1
    
    return category_counter


def build_sunburst_data(category_counter, use_abbreviation=True, bilingual=False):
    """
    构建旭日图所需的数据结构
    
    Args:
        category_counter: 类别统计Counter
        use_abbreviation: 是否使用缩写
        bilingual: 是否显示双语（中英文）
        
    Returns:
        OrderedDict，格式为 {group: [category1, category2, ...]}
    """
    sunburst_data = OrderedDict()
    
    for group_name, group_info in CATEGORY_GROUPS.items():
        group_categories = []
        
        for cat_id in group_info['categories']:
            count = category_counter.get(cat_id, 0)
            
            # 跳过没有样本的类别
            if count == 0:
                continue
            
            # 根据参数选择标签格式 - removed truncation to prevent text cutoff
            if use_abbreviation:
                label = CATEGORY_ABBREVIATIONS.get(cat_id, cat_id)
            elif bilingual:
                zh_name = CATEGORY_NAMES_ZH.get(cat_id, cat_id)
                en_name = CATEGORY_NAMES_EN.get(cat_id, cat_id)
                # No truncation - let matplotlib handle text wrapping
                label = f"{zh_name}\n{en_name}"
            else:
                label = CATEGORY_NAMES_EN.get(cat_id, cat_id)
                # No truncation - let matplotlib handle text wrapping
            
            # 将类别添加count次（用于统计）
            group_categories.extend([label] * count)
        
        # 只添加非空的组
        if group_categories:
            # 使用双语标签作为组名
            if bilingual:
                group_label = f"{group_info['name_zh']}\n{group_name}"
            else:
                group_label = group_name
            sunburst_data[group_label] = group_categories
    
    return sunburst_data


def print_category_stats(category_counter):
    """
    打印类别统计信息
    
    Args:
        category_counter: 类别统计Counter
    """
    print("="*80)
    print("类别分布统计")
    print("="*80)
    
    total_samples = sum(category_counter.values())
    
    print(f"\n总样本数: {total_samples}\n")
    print(f"{'ID':<5} {'缩写':<8} {'中文名称':<30} {'英文名称':<35} {'数量':<8} {'占比':<8}")
    print("-"*80)
    
    # 按类别ID排序
    for cat_id in sorted(category_counter.keys()):
        count = category_counter[cat_id]
        abbr = CATEGORY_ABBREVIATIONS.get(cat_id, cat_id)
        zh_name = CATEGORY_NAMES_ZH.get(cat_id, "Unknown")
        en_name = CATEGORY_NAMES_EN.get(cat_id, "Unknown")
        pct = count / total_samples * 100 if total_samples > 0 else 0
        
        print(f"{cat_id:<5} {abbr:<8} {zh_name:<30} {en_name:<35} {count:<8} {pct:>6.2f}%")
    
    print("\n" + "="*80)
    print("大类分布统计")
    print("="*80)
    
    for group_name, group_info in CATEGORY_GROUPS.items():
        group_count = sum(category_counter.get(cat_id, 0) for cat_id in group_info['categories'])
        group_pct = group_count / total_samples * 100 if total_samples > 0 else 0
        print(f"{group_info['name_zh']:<15} ({group_name:<25}): {group_count:>5} ({group_pct:>5.2f}%)")
    
    print("="*80)


def main():
    """主函数"""
    print("开始生成类别分布旭日图...\n")
    
    # 数据文件路径
    data_file = Path("data/SafeBuild_mixed_mcq.jsonl")
    output_dir = Path("analysis_outputs")
    output_dir.mkdir(exist_ok=True)
    
    if not data_file.exists():
        print(f"[ERROR] 数据文件不存在: {data_file}")
        return
    
    # 加载类别统计
    print(f"正在加载数据: {data_file}")
    category_counter = load_category_stats(data_file)
    
    # 打印统计信息
    print_category_stats(category_counter)
    
    # 生成颜色方案
    groups = list(CATEGORY_GROUPS.keys())
    colors = sns.color_palette("Set2", len(groups)).as_hex()
    group_colors = {group: colors[i] for i, group in enumerate(groups)}
    
    # 设置字体
    plt.rcParams['font.family'] = ["Times New Roman"]
    
    # 生成三种版本的旭日图（PNG和PDF格式）
    
    # 1. 使用缩写（简洁版）
    print("\n生成旭日图 1: 使用缩写...")
    sunburst_data_abbr = build_sunburst_data(category_counter, use_abbreviation=True, bilingual=False)
    for fmt in ['png', 'pdf']:
        plot_sunburst(
            raw_topics=sunburst_data_abbr,
            base_colors=group_colors,
            save_path=str(output_dir / f"category_sunburst_abbreviated.{fmt}"),
            font_family=plt.rcParams['font.family'],
            show=False
        )
        print(f"[OK] 已保存: {output_dir / f'category_sunburst_abbreviated.{fmt}'}")
    
    # 2. 使用完整英文名称
    print("\n生成旭日图 2: 使用完整英文名称...")
    sunburst_data_en = build_sunburst_data(category_counter, use_abbreviation=False, bilingual=False)
    for fmt in ['png', 'pdf']:
        plot_sunburst(
            raw_topics=sunburst_data_en,
            base_colors=group_colors,
            save_path=str(output_dir / f"category_sunburst_english.{fmt}"),
            font_family=['Arial', 'DejaVu Sans'],
            show=False
        )
        print(f"[OK] 已保存: {output_dir / f'category_sunburst_english.{fmt}'}")
    
    # 3. 使用双语（中英文）
    print("\n生成旭日图 3: 使用双语标签...")
    # 为双语版本创建新的颜色映射
    sunburst_data_bilingual = build_sunburst_data(category_counter, use_abbreviation=False, bilingual=True)
    bilingual_group_colors = {}
    for group_name, group_info in CATEGORY_GROUPS.items():
        bilingual_label = f"{group_info['name_zh']}\n{group_name}"
        bilingual_group_colors[bilingual_label] = group_colors.get(group_name, "#888888")
    
    for fmt in ['png', 'pdf']:
        plot_sunburst(
            raw_topics=sunburst_data_bilingual,
            base_colors=bilingual_group_colors,
            save_path=str(output_dir / f"category_sunburst_bilingual.{fmt}"),
            font_family=plt.rcParams['font.family'],
            show=False
        )
        print(f"[OK] 已保存: {output_dir / f'category_sunburst_bilingual.{fmt}'}")
    
    print("\n" + "="*80)
    print("[SUCCESS] 所有旭日图生成完成！")
    print(f"输出目录: {output_dir.absolute()}")
    print("="*80)


if __name__ == "__main__":
    main()
