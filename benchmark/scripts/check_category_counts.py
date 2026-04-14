#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
from collections import Counter

counter = Counter()
with open('data/SafeBuild_mixed_mcq.jsonl', 'r', encoding='utf-8') as f:
    for line in f:
        if line.strip():
            data = json.loads(line)
            counter[data['gt_category_id']] += 1

print("类别统计:")
for k, v in sorted(counter.items()):
    print(f"{k}: {v}")
print(f"\nTotal: {sum(counter.values())}")
