import json
import numpy as np
import matplotlib.pyplot as plt
from sklearn.neighbors import NearestNeighbors
import matplotlib.colors as mcolors
import os
from tqdm import tqdm
from pathlib import Path

# ===========================
# 1. 配置路径
# ===========================
ARTIFACT_DIR = Path(__file__).resolve().parent
DATA_DIR = ARTIFACT_DIR.parent.parent / "data"

EMB_PATH = ARTIFACT_DIR / "llava_final_embeddings.npy"
SCORE_PATH = ARTIFACT_DIR / "llava_final_embeddings_scores.npy"
FULL_JSONL = ARTIFACT_DIR / "llava_final_valid.jsonl"
GEMS_OUTPUT = DATA_DIR / "unimax_selected_llava_nov_10_clean.json"

# 绘图配置
GRID_SIZE = 8       # 网格数量 (12x12)，这个数越小，方块越大，越像乐高积木
CMAP = 'viridis'     # 推荐 'viridis' 或 'Blues'
SHOW_NUMBERS = True  # 是否在格子里显示具体数值？(True会更像统计图)

# ===========================
# 2. 数据恢复 (同前)
# ===========================
print(">>> 1. Recovering indices...")
gems_paths = set()
try:
    with open(GEMS_OUTPUT, 'r') as f:
        data = json.load(f)
        for item in data:
            p = item.get('orig_image_path') or item.get('image')
            if p: gems_paths.add(p)
except:
    with open(GEMS_OUTPUT, 'r') as f:
        for line in f:
            try:
                item = json.loads(line)
                p = item.get('orig_image_path') or item.get('image')
                if p: gems_paths.add(p)
            except: continue

gems_indices = []
print(f"   -> Scanning metadata...")
with open(FULL_JSONL, 'r') as f:
    for idx, line in tqdm(enumerate(f)):
        try:
            item = json.loads(line)
            p = item.get('orig_image_path') or item.get('image')
            if p and p in gems_paths:
                gems_indices.append(idx)
        except: continue

gems_indices = np.array(gems_indices)
print(f"   -> Loaded {len(gems_indices)} samples.")

# ===========================
# 3. 计算轴数据
# ===========================
print(">>> 2. Computing Metrics...")
X_gems = np.load(EMB_PATH, mmap_mode='r')[gems_indices]
scores_gems = np.load(SCORE_PATH, mmap_mode='r')[gems_indices]

# Y轴: Representativeness (局部密度)
knn = NearestNeighbors(n_neighbors=20, n_jobs=-1)
knn.fit(X_gems)
distances, _ = knn.kneighbors(X_gems)
avg_dist = distances.mean(axis=1)
# 归一化 density (越大越代表性强)
density_score = 1 / (avg_dist + 1e-6)
y_data = (density_score - density_score.min()) / (density_score.max() - density_score.min())

# X轴: Uncertainty
x_data = (scores_gems - scores_gems.min()) / (scores_gems.max() - scores_gems.min())

# ===========================
# 4. 核心：绘制方块平铺图
# ===========================
print(">>> 3. Plotting Tile Map...")

plt.figure(figsize=(9, 8), dpi=300)

# 计算 2D 直方图统计
H, xedges, yedges = np.histogram2d(x_data, y_data, bins=GRID_SIZE, range=[[0, 1], [0, 1]])
# H 需要转置才能对应 imshow/pcolormesh 的坐标系
H = H.T 

# 创建颜色映射 (让0值显示为浅灰色或白色，不干扰视线)
# 使用 Mask 遮住 0 值，让背景透出来
H_masked = np.ma.masked_where(H == 0, H)

# 绘制方块 (pcolormesh)
# edgecolors='white', linewidth=2 是关键！它画出了方块之间的沟壑
mesh = plt.pcolormesh(
    xedges, yedges, H_masked, 
    cmap=CMAP, 
    edgecolors='white', 
    linewidth=2,
    shading='flat'
)

# 添加 Colorbar
cb = plt.colorbar(mesh)
cb.set_label('Count of Selected Samples', fontsize=12, labelpad=10)

# (可选) 在格子里写上数字
if SHOW_NUMBERS:
    # 计算每个格子的中心点
    x_centers = (xedges[:-1] + xedges[1:]) / 2
    y_centers = (yedges[:-1] + yedges[1:]) / 2
    
    # 遍历每个格子写字
    for i in range(GRID_SIZE):
        for j in range(GRID_SIZE):
            count = int(H[j, i]) # 注意 H 的索引是 [y, x]
            if count > 0:
                # 智能调整字体颜色：深色背景用白字，浅色背景用黑字
                # 这里简单处理：如果数量很大(颜色深)，用白色
                text_color = 'white' if count < H.max() * 0.5 else 'black'
                plt.text(x_centers[i], y_centers[j], str(count), 
                         ha='center', va='center', 
                         color=text_color, fontsize=9, fontweight='bold')

# 装饰
plt.xlabel('Epistemic Uncertainty', fontsize=14, fontweight='bold')
plt.ylabel('Representativeness (Density)', fontsize=14, fontweight='bold')
plt.title(f"Distribution of GEMS Core Subset (N={len(gems_indices)})", fontsize=15, pad=15)

# 设置坐标轴范围和刻度
plt.xlim(0, 1)
plt.ylim(0, 1)
# 隐藏多余的边框，让方块更突出
plt.gca().spines['top'].set_visible(False)
plt.gca().spines['right'].set_visible(False)

plt.tight_layout()
save_path = ARTIFACT_DIR / "gems_tile_distribution.png"
plt.savefig(save_path, dpi=300)
print(f"✅ Plot saved to {save_path}")
