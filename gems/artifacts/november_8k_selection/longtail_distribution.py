import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

np.random.seed(42)

fig, ax = plt.subplots(figsize=(14, 7), dpi=300)

# ===========================
# 1. 蓝色密集点云 (Easy Cases) — 左上角
# ===========================
# 用高斯分布生成密集的点云
n_easy = 600
easy_x = np.random.normal(loc=1.8, scale=0.7, size=n_easy)
easy_y = np.random.normal(loc=5.5, scale=1.5, size=n_easy)
# 裁剪到合理范围
easy_x = np.clip(easy_x, 0.3, 4.0)
easy_y = np.clip(easy_y, 1.5, 8.5)

ax.scatter(easy_x, easy_y, c='#7EC8E3', s=28, alpha=0.6, edgecolors='none', zorder=3)

# ===========================
# 2. 红色稀疏散点 (Corner Cases) — 右下角
# ===========================
n_corner = 45
corner_x = np.random.uniform(4.5, 10.5, size=n_corner)
corner_y = np.random.uniform(0.2, 1.8, size=n_corner)
# 让右边的点稍微多一些
corner_x2 = np.random.uniform(7.0, 10.8, size=20)
corner_y2 = np.random.uniform(0.3, 1.5, size=20)
corner_x = np.concatenate([corner_x, corner_x2])
corner_y = np.concatenate([corner_y, corner_y2])

ax.scatter(corner_x, corner_y, c='#E74C3C', s=40, alpha=0.75, edgecolors='none', zorder=3)

# ===========================
# 3. 长尾分布虚线曲线
# ===========================
curve_x = np.linspace(1.5, 11.5, 300)
# 用幂函数模拟长尾曲线
curve_y = 8.0 / (curve_x ** 1.1) + 0.3
ax.plot(curve_x, curve_y, 'k--', linewidth=3.5, alpha=0.8, zorder=2)

# 曲线上标注文字 "The Long-tail Distribution"（沿曲线倾斜）
ax.text(6.2, 2.6, "The Long-tail Distribution", fontsize=20, fontstyle='italic',
        color='#333333', rotation=-18, ha='center', va='bottom', fontweight='bold')

# ===========================
# 5. 文字标注
# ===========================
# "Easy Cases" 标注 (蓝色)
ax.text(3.5, 8.2, "Easy Cases", fontsize=26, fontweight='bold', color='#2980B9',
        ha='center', va='bottom', zorder=5)
ax.text(3.5, 7.2, "(Abundant, Redundant, Mostly Sunny)", fontsize=16, color='#333333',
        ha='center', va='bottom', zorder=5)

# "Corner Cases" 标注 (红色)
ax.text(10.0, 3.4, "Corner Cases", fontsize=26, fontweight='bold', color='#B71C1C',
        ha='center', va='bottom', zorder=5)
ax.text(10.0, 2.4, "(Rare, Long-tail,\nNight/Extreme)", fontsize=16, color='#333333',
        ha='center', va='bottom', zorder=5, linespacing=1.3)

# ===========================
# 6. 坐标轴 (箭头风格)
# ===========================
ax.set_xlim(-0.5, 12)
ax.set_ylim(-0.8, 9.5)

# 隐藏默认边框
for spine in ax.spines.values():
    spine.set_visible(False)
ax.set_xticks([])
ax.set_yticks([])

# 手动画箭头坐标轴
arrow_props = dict(arrowstyle='->', linewidth=2, color='black')
# X轴箭头
ax.annotate('', xy=(11.8, 0), xytext=(0, 0),
            arrowprops=arrow_props, zorder=6)
# Y轴箭头
ax.annotate('', xy=(0, 9.2), xytext=(0, 0),
            arrowprops=arrow_props, zorder=6)

# 轴标签
ax.text(6.0, -0.6, "Risk & Complexity", fontsize=22, fontweight='bold',
        ha='center', va='top', color='black')
ax.text(-0.4, 4.5, "Data Volume\n(Frequency)", fontsize=22, fontweight='bold',
        ha='center', va='center', rotation=90, color='black', linespacing=1.2)

plt.tight_layout()

# 保存 SVG
save_path = "longtail_distribution.svg"
plt.savefig(save_path, format='svg', bbox_inches='tight', transparent=True)
print(f"✅ Saved to {save_path}")

# 保存 PNG
save_path_png = "longtail_distribution.png"
plt.savefig(save_path_png, dpi=300, bbox_inches='tight', transparent=True)
print(f"✅ Saved to {save_path_png}")

plt.show()
