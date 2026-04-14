import json
import os
from typing import Dict, List, Tuple

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib import font_manager
from scipy.interpolate import make_interp_spline


CATEGORY_ABBREVIATIONS = {
    "00": "NH",  # No Hazard
    "01": "SM",  # Safety Management
    "02": "CC",  # Civilized Construction
    "03": "TC",  # Tube and Coupler Scaffold
    "04": "PF",  # Portal Frame Scaffold
    "06": "RL",  # Ring-Lock Scaffold
    "08": "CA",  # Cantilever Scaffold
    "09": "AS",  # Attached Self-climbing Scaffold
    "10": "SW",  # Suspended Working Platform
    "12": "FP",  # Foundation Pit
    "15": "UE",  # Underground Excavation
    "20": "WH",  # Working at Heights
    "21": "TE",  # Temporary Electrical
    "22": "SS",  # Steel Structure
    "23": "MH",  # Material Hoist
    "24": "CH",  # Construction Hoist
    "25": "TC",  # Tower Crane
    "26": "HO",  # Hoisting Operations
    "29": "CS",  # Confined Space
    "30": "TL",  # Tools and Equipment
}
CATEGORY_ABBREVIATIONS = {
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

def _value_to_area(values: np.ndarray, min_size: float, max_size: float) -> np.ndarray:
    values = np.clip(values, 0.0, 1.0)
    return min_size + values * (max_size - min_size)


def _load_category_stats(path: str, category_codes: List[str]) -> Tuple[np.ndarray, np.ndarray]:
    with open(path, "r", encoding="utf-8") as f:
        payload = json.load(f)

    cat_acc = payload.get("category_accuracy", {})
    values = []
    totals = []
    missing = []
    for code in category_codes:
        if code in cat_acc:
            values.append(cat_acc[code].get("accuracy", 0.0))
            totals.append(cat_acc[code].get("total", 0))
        else:
            values.append(0.0)
            totals.append(0)
            missing.append(code)
    if missing:
        print(f"[warn] Missing categories in {path}: {', '.join(missing)}")
    return np.array(values, dtype=float), np.array(totals, dtype=int)


def _value_to_radius(values: np.ndarray, r_min: float, r_max: float) -> np.ndarray:
    values = np.clip(values, 0.0, 1.0)
    return r_min + values * (r_max - r_min)


def plot_radar_with_bubbles(
    categories: List[str],
    model_to_values: Dict[str, np.ndarray],
    save_path: str,
    rgrids: List[float] = None,
    r_min: float = 0.2,
    r_max: float = 1.0,
):
    """
    Radar chart for category accuracies (0-1):
    - Filled polygons show accuracy distribution per model.
    - Outer ring bubbles show accuracies (area proportional to value).
    """
    if rgrids is None:
        rgrids = [0.0, 1 / 3, 2 / 3, 1.0]

    n = len(categories)
    theta = np.linspace(0, 2 * np.pi, n, endpoint=False)
    theta_closed = np.concatenate([theta, [theta[0]]])

    plt.rcParams.update({"font.family": ["Times New Roman"]})
    # 增大画布尺寸，为长标签提供更多空间
    fig = plt.figure(figsize=(18.0, 14.0), dpi=3000)
    ax = plt.subplot(111, polar=True)

    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    # 设置标签
    ax.set_thetagrids(theta * 180 / np.pi, categories, fontsize=25)  # 调整字体
    # 手动调整标签位置，给标签更多空间，避免截断和重叠，并设置加粗
    for label in ax.get_xticklabels():
        label.set_horizontalalignment("center")
        label.set_weight("bold")
    # 调整标签位置（通过增加半径上限和手动设置标签位置）
    ax.tick_params(pad=20)  # 调整刻度标签与轴的距离
    rgrid_radii = _value_to_radius(np.array(rgrids, dtype=float), r_min, r_max)
    rgrid_labels = [f"{v:.2f}".rstrip("0").rstrip(".") for v in rgrids]
    ax.set_rgrids(rgrid_radii, labels=rgrid_labels, angle=90, fontsize=23)  # 调整刻度标签字体
    # 设置刻度标签加粗
    for label in ax.get_yticklabels():
        label.set_weight("bold")
    ax.grid(True, color="#d9d9d9", linewidth=0.8)

    # 增加半径上限，为长标签留出更多空间
    ax.set_rlim(0, r_max + 0.35)

    colors = ["#69C3B7", "#7C6FD4", "#6FA7D6"]
    model_items = list(model_to_values.items())
    model_colors = {model: colors[i % len(colors)] for i, (model, _) in enumerate(model_items)}

    for idx, (model, values) in enumerate(model_items):
        values = np.asarray(values)
        radii = _value_to_radius(values, r_min, r_max)
        values_closed = np.concatenate([radii, [radii[0]]])
        color = model_colors[model]
        ax.plot(theta_closed, values_closed, color=color, linewidth=2.0, alpha=0.9, label=model)
        ax.fill(theta_closed, values_closed, color=color, alpha=0.25)

    bubble_step = (r_max - r_min) / 3.0
    bubble_size_scale = 3.0  # 与图例保持一致的比例
    for idx, (model, values) in enumerate(model_items):
        values = np.asarray(values)
        sizes = _value_to_area(values, min_size=12, max_size=240) * bubble_size_scale
        r = np.full(n, r_min + (idx + 1) * bubble_step)
        color = model_colors[model]
        ax.scatter(
            theta,
            r,
            s=sizes,
            color=color,
            alpha=0.5,
            edgecolor="white",
            linewidth=0.6,
            zorder=3,
        )

    # ax.text(
    #     0.5,
    #     0.5,
    #     "Accuracy\n(0-1)",
    #     transform=ax.transAxes,
    #     ha="center",
    #     va="center",
    #     fontsize=25,  # 增大中心文本字体
    #     color="#4d4d4d",
    #     weight="bold",  # 加粗
    # )

    legend_order = list(model_to_values.keys())[::-1]
    model_handles = [
        Line2D(
            [0],
            [0],
            color=model_colors[label],
            marker="o",
            markersize=22,  # 进一步增大标记大小
            linewidth=4.5,  # 进一步增大线条宽度
            markerfacecolor=model_colors[label],
            label=label,
        )
        for label in legend_order
    ]
    # 调整布局：为长标签留出更多边距空间
    fig.subplots_adjust(right=0.80, top=0.92, bottom=0.08, left=0.08)

    # 设置图例字体为加粗
    prop = font_manager.FontProperties(weight='bold', size=25)
    title_prop = font_manager.FontProperties(weight='bold', size=29)
    model_leg = fig.legend(
        handles=model_handles,
        title="Model",
        loc="upper right",
        bbox_to_anchor=(0.98, 0.95),  # 调整位置，更紧凑
        frameon=True,
        fancybox=True,
        shadow=True,
        framealpha=1,
        edgecolor="#cccccc",
        facecolor="white",
        prop=prop,  # 使用加粗字体
        title_fontproperties=title_prop,  # 标题使用加粗字体
        handlelength=2.5,  # 增大图例线条长度
        columnspacing=1.2,  # 调整列间距
    )
    ax.add_artist(model_leg)

    size_demo = np.array([0.2, 0.5, 0.8], dtype=float)
    size_scale = 3.0  # 进一步增大气泡图例的尺寸
    size_handles = [
        plt.scatter(
            [],
            [],
            s=_value_to_area(size_demo, 12, 240)[i] * size_scale,
            color="#9e9e9e",
            alpha=0.6,
            edgecolor="white",
            linewidths=1.5,
        )
        for i in range(len(size_demo))
    ]
    # size_leg = fig.legend(
    #     size_handles,
    #     [f"{x:.1f}" for x in size_demo],
    #     title="Accuracy",
    #     loc="lower right",
    #     bbox_to_anchor=(0.92, 0.15),  # 减小与上方图例的间距
    #     frameon=True,
    #     fancybox=True,
    #     shadow=True,
    #     framealpha=1,
    #     edgecolor="#cccccc",
    #     facecolor="white",
    #     prop=prop,  # 使用加粗字体
    #     title_fontproperties=title_prop,  # 标题使用加粗字体
    #     handlelength=2.5,  # 增大图例标记间距
    #     columnspacing=1.2,  # 调整列间距
    # )
    # ax.add_artist(size_leg)

    # 不使用 tight_layout，避免裁剪顶部标签
    # fig.tight_layout()
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    # Save PNG
    fig.savefig(save_path, dpi=300)
    # Save PDF version
    pdf_path = os.path.splitext(save_path)[0] + ".pdf"
    fig.savefig(pdf_path, format="pdf", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    min_total = 20

    category_codes = list(CATEGORY_ABBREVIATIONS.keys())
    categories = [CATEGORY_ABBREVIATIONS[c] for c in category_codes]

    model_order = [
        ("qwen3-vl-4b-instruct", os.path.join("score", "Qwen3-VL-4B-Instruct", "mcq_scores.json")),
        ("gpt-4o", os.path.join("score", "gpt-4o", "mcq_scores.json")),
        ("kimi-k2.5", os.path.join("score", "kimi-k2.5", "mcq_scores.json")),
    ]

    model_to_values = {}
    model_to_totals = {}
    for model, path in model_order:
        acc, totals = _load_category_stats(path, category_codes)
        model_to_values[model] = acc
        model_to_totals[model] = totals

    keep_mask = np.ones(len(category_codes), dtype=bool)
    for totals in model_to_totals.values():
        keep_mask &= totals > min_total

    if not np.any(keep_mask):
        raise ValueError(f"No categories left after filtering with min_total > {min_total}")

    filtered_codes = [c for c, keep in zip(category_codes, keep_mask) if keep]
    filtered_categories = [CATEGORY_ABBREVIATIONS[c] for c in filtered_codes]
    filtered_model_to_values = {
        model: values[keep_mask] for model, values in model_to_values.items()
    }

    output_path = os.path.join("analysis_outputs", "radar_models_acc.png")
    plot_radar_with_bubbles(
        filtered_categories,
        filtered_model_to_values,
        output_path,
        r_min=0.2,
        r_max=1.0,
    )
