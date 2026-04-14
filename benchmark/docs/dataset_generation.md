# 数据集生成说明

## 概述

`create_dataset.py` 脚本用于从多个数据源生成混合的MCQ和Description任务数据集,使用英文类别标签和基于混淆矩阵的选项生成。

## 功能特性

- **数据合并**: 合并 `unisafe_benchmark_golden_nov.jsonl` (821条) 和 `unisafe_benchmark_golden.jsonl` (2508条)
- **自动去重**: 基于唯一ID去除重复数据
- **英文翻译**: 将20个中文类别标签翻译为英文
- **智能分配**: 按2:1比例分配MCQ和Description任务,每个类别独立分配保持平衡
- **混淆选项生成**: 使用 `category_confusion.json` 为MCQ任务生成合理的干扰项
- **数据验证**: 自动验证生成的数据完整性

## 使用方法

### 基本用法

```bash
cd benchmark
python src/create_dataset.py
```

### 高级选项

```bash
python src/create_dataset.py \
  --nov-file data/unisafe_benchmark_golden_nov.jsonl \
  --golden-file data/unisafe_benchmark_golden.jsonl \
  --confusion-file data/category_confusion.json \
  --output-dir data/ \
  --mcq-ratio 2.0 \
  --desc-ratio 1.0 \
  --seed 42
```

### 参数说明

- `--nov-file`: Nov数据文件路径 (默认: data/unisafe_benchmark_golden_nov.jsonl)
- `--golden-file`: Golden数据文件路径 (默认: data/unisafe_benchmark_golden.jsonl)
- `--confusion-file`: 混淆矩阵文件路径 (默认: data/category_confusion.json)
- `--output-dir`: 输出目录 (默认: data/)
- `--mcq-ratio`: MCQ比例 (默认: 2.0)
- `--desc-ratio`: Description比例 (默认: 1.0)
- `--seed`: 随机种子 (默认: 42)

## 输出文件

脚本生成两个JSONL文件:

### 1. MCQ任务: `unisafe_benchmark_mixed_mcq.jsonl`

每行是一个JSON对象,格式如下:

```json
{
  "id": "20251101_001-01-20251101-04-EF1(1)_id",
  "image_path": "images/001-01-20251101-04-EF1(1).jpg",
  "task_type": "hazard_mcq",
  "question": "Identify the primary construction safety hazard shown in the image.",
  "options": {
    "A": "Safety Management",
    "B": "No Hazard",
    "C": "Construction Electricity",
    "D": "Construction Machinery"
  },
  "answer": "B",
  "gt_category_id": "00",
  "gt_description": "The construction site is orderly...",
  "judge_criteria": {...}
}
```

**特点:**
- 4个英文选项 (A/B/C/D)
- 1个正确答案 + 3个来自混淆矩阵的干扰项
- 选项顺序随机打乱

### 2. Description任务: `unisafe_benchmark_mixed_description.jsonl`

每行是一个JSON对象,格式如下:

```json
{
  "id": "20251101_001-01-20251101-01-EF0(1)_id",
  "image_path": "images/001-01-20251101-01-EF0(1).jpg",
  "task_type": "hazard_description",
  "gt_category_id": "00",
  "gt_description": "The construction site is orderly...",
  "judge_criteria": {
    "key_objects": ["barrier", "ground"],
    "violation": "None",
    "regulation_ref": "GB/OSHA Construction Safety Standard"
  }
}
```

## 类别英文映射

| 类别ID | 中文 | 英文 |
|--------|------|------|
| 00 | 无隐患 | No Hazard |
| 01 | 安全管理类隐患 | Safety Management |
| 02 | 文明施工类隐患 | Civilized Construction |
| 03 | 扣件式钢管脚手架类隐患 | Coupler Steel Pipe Scaffold |
| 04 | 门式钢管脚手架类隐患 | Frame Steel Pipe Scaffold |
| 06 | 承插型盘扣式钢管脚手架类隐患 | Cup-lock Steel Pipe Scaffold |
| 08 | 悬挑式脚手架类隐患 | Cantilever Scaffold |
| 09 | 附着式升降脚手架类隐患 | Attached Lifting Scaffold |
| 10 | 高处作业吊篮类隐患 | Suspended Working Platform |
| 12 | 基坑工程类隐患 | Foundation Pit Engineering |
| 15 | 暗挖工程类隐患 | Underground Excavation |
| 20 | 高处作业类隐患 | Working at Heights |
| 21 | 施工用电类隐患 | Construction Electricity |
| 22 | 钢结构施工类隐患 | Steel Structure Construction |
| 23 | 物料提升机类隐患 | Material Hoist |
| 24 | 施工升降机类隐患 | Construction Elevator |
| 25 | 塔式起重机类隐患 | Tower Crane |
| 26 | 起重吊装类隐患 | Hoisting Operations |
| 29 | 有限空间类隐患 | Confined Space |
| 30 | 施工机具类隐患 | Construction Machinery |

## 生成统计示例

```
================================================================================
DATA GENERATION COMPLETE
================================================================================

Output files:
  MCQ: benchmark/data/unisafe_benchmark_mixed_mcq.jsonl
  Description: benchmark/data/unisafe_benchmark_mixed_description.jsonl

Statistics:
  Total items: 3326
  MCQ items: 2211 (valid: 2211)
  Description items: 1115 (valid: 1105)
  MCQ:Description ratio: 1.98:1

Category distribution:
  00 (No Hazard): MCQ=784, Desc=392
  01 (Safety Management): MCQ=394, Desc=197
  02 (Civilized Construction): MCQ=422, Desc=211
  ...
```

## 混淆选项生成算法

1. 对于每个MCQ任务,获取正确答案的类别ID (如 "00")
2. 从 `category_confusion.json` 查找该类别的混淆类别列表
3. 随机选择3个混淆类别作为错误选项
4. 将4个类别ID翻译成英文标签
5. 随机打乱顺序并分配到 A/B/C/D
6. 记录正确答案的字母

**示例:**
- 类别 "00" 的混淆类别: ["02", "01", "30", "21"]
- 随机选3个: ["01", "21", "02"]
- 生成选项:
  - A: Safety Management (01)
  - B: No Hazard (00) ← 正确答案
  - C: Construction Electricity (21)
  - D: Civilized Construction (02)

## 数据验证

脚本自动验证:
- ✅ 所有MCQ有4个选项
- ✅ 答案字母在选项中存在
- ✅ 所有数据有有效的 `image_path`
- ✅ 所有 `category_id` 都有对应的英文翻译
- ✅ MCQ:Description 比例约为 2:1
- ✅ 混淆选项不包含正确答案

## 注意事项

1. **数据去重**: 脚本使用 `id` 字段作为唯一键进行去重
2. **随机性**: 使用 `--seed` 参数可以确保结果可重现
3. **类别平衡**: 每个类别独立按比例分配,保持类别分布平衡
4. **错误处理**: 缺少 `gt_description` 的数据会被标记但仍会保留

## 依赖关系

- Python 3.7+
- 无需额外依赖包 (仅使用标准库)

## 相关文件

- `src/create_dataset.py` - 数据集生成脚本
- `src/config.py` - 配置和常量定义
- `src/utils/data_loader.py` - 数据加载工具
- `data/category.txt` - 类别定义
- `data/category_confusion.json` - 混淆矩阵
