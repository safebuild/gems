# plot.py

import os
import json
from collections import Counter, OrderedDict
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.ticker import MaxNLocator
import numpy as np
import matplotlib.colors as mcolors

# ==============================
# Domain to MCP Mapping (as provided)
# ==============================
DOMAIN_TO_MCP = {
    "Commerce": [
        "PriceComparison", 
        "Retail", 
        "CarPrice"
    ],
    "Finance": [
        "CryptoPrice", 
        "FinancialDatasets", 
        "KospiKosdaqStock", 
        "TradingBot", 
        "YahooFinance"
    ],
    "Travel": [
        "Airline", 
        "ChinaRailway", 
        "Didi", 
        "HKBus", 
        "HotelBooking", 
        "TravelBooking", 
        "UUPaoTui",     
        "VehicleControl"
    ],
    "Office": [
        "Calendar", "Canvas", "ExcelServer", "GoogleSheets", "GoogleTasks", 
        "Notion", "TickTick", "Posting", "Message", "WhatsApp",
        "SimpleArxiv", "GitHubServer", "GitServer", "GithubTrending", "HackerNews",
        "TicketManagementSystem" 
    ],
    "Lifestyle": [
        "GameTrending", "LeagueOfLegends", "MovieRecommender", "Valorant", 
        "WuWa", "TFTServer", "HowToCook",
        "MetMuseum",       
        "FruityviceServer",
        "CampusCard"       
    ],
    "Utilities": [
        "Maps",         
        "Weather",         
        "Kuaidi100",      
        "Telecom",        
        "Filesystem",      
        "GorillaFileSystem", 
        "HugeiconsServer"  
    ]
}

# ==============================
# Sunburst Plot Helper Functions
# ==============================
def lighten(color: str, amount: float):
    r, g, b = mcolors.to_rgb(color)
    r = r + (1 - r) * amount
    g = g + (1 - g) * amount
    b = b + (1 - b) * amount
    return (r, g, b)

def nice_inner_rotation(angle_deg: float) -> float:
    rot = angle_deg - 90
    while rot < -90:
        rot += 180
    while rot > 90:
        rot -= 180
    return rot

def build_parents(raw_topics: OrderedDict, aggregate_duplicates: bool = True):
    parents = []
    for topic, subs in raw_topics.items():
        if not aggregate_duplicates:
            parents.append((topic, [(s, 1) for s in subs]))
            continue
        counter = OrderedDict()
        for s in subs:
            counter[s] = counter.get(s, 0) + 1
        parents.append((topic, [(s, c) for s, c in counter.items()]))
    return parents

def plot_sunburst(
    raw_topics: OrderedDict,
    base_colors: dict,
    save_path: str,
    font_family=None,
    show: bool = False,
):
    if font_family is None:
        font_family = ["Calibri", "Aptos", "DejaVu Sans"]
    
    plt.rcParams.update({"font.family": font_family})

    PARENTS = build_parents(raw_topics, aggregate_duplicates=True)
    total_count = sum(sum(v for _, v in children) for _, children in PARENTS)

    # Inner ring
    parent_names = [p for p, _ in PARENTS]
    parent_sizes = [sum(v for _, v in children) for _, children in PARENTS]
    parent_colors = [base_colors.get(p, "#888888") for p in parent_names]

    # Outer ring
    child_sizes, child_colors = [], []
    for parent, children in PARENTS:
        base = base_colors.get(parent, "#888888")
        k = len(children)
        amounts = np.linspace(0.35, 0.65, max(k, 1))
        for (_, val), amt in zip(children, amounts):
            child_sizes.append(val)
            child_colors.append(lighten(base, float(amt)))

    # Create figure - normal size
    fig, ax = plt.subplots(figsize=(12, 12), subplot_kw=dict(aspect="equal"))
    startangle = 90

    # Outer ring - normal radius
    wedges_outer, _ = ax.pie(
        child_sizes,
        radius=1.3,
        startangle=startangle,
        counterclock=False,
        colors=child_colors,
        wedgeprops=dict(width=0.25, edgecolor="white", linewidth=1.5),
    )

    # Inner ring - normal radius
    wedges_inner, _ = ax.pie(
        parent_sizes,
        radius=1.0,
        startangle=startangle,
        counterclock=False,
        colors=parent_colors,
        wedgeprops=dict(width=0.5, edgecolor="white", linewidth=3.0),
    )

    # Center hole
    ax.add_artist(plt.Circle((0, 0), 0.4, color="white", zorder=10))

    # Inner labels (domains) - normal font size and bold
    for w, name, total in zip(wedges_inner, parent_names, parent_sizes):
        ang = 0.5 * (w.theta1 + w.theta2)
        theta = np.deg2rad(ang)
        r = 0.75
        x, y = r * np.cos(theta), r * np.sin(theta)
        fontsize = 16 if total > 50 else 14
        pct = 100.0 * total / total_count if total_count > 0 else 0
        ax.text(
            x, y, f"{name}\n({pct:.1f}%)",
            ha="center", va="center",
            color="white",
            fontsize=fontsize,
            fontweight="bold",
            rotation=nice_inner_rotation(ang),
            rotation_mode="anchor",
        )

    # Outer labels (MCP servers) – only for segments >= threshold
    MIN_RATIO = 0.0175
    current_idx = 0

    for parent, children in PARENTS:
        for child_name, child_count in children:
            w = wedges_outer[current_idx]
            ratio = child_count / total_count if total_count > 0 else 0

            if ratio >= MIN_RATIO:
                ang = 0.5 * (w.theta1 + w.theta2)
                theta = np.deg2rad(ang)

                # Slightly vary radius to reduce overlap - closer to chart
                base_r = 1.35
                # Add small radial jitter based on index or angle
                r = base_r + 0.03 * np.sin(3 * theta)  # harmonic wiggle

                x, y = r * np.cos(theta), r * np.sin(theta)
                ha = "left" if x > 0 else "right"
                pct = 100.0 * child_count / total_count if total_count > 0 else 0
                label_text = f"{child_name} ({pct:.1f}%)"

                ax.text(
                    x, y, label_text,
                    ha=ha, va="center", fontsize=16, color="black", fontweight="bold"
                )
            current_idx += 1

    # Normal limits
    ax.set_xlim(-1.8, 1.8)
    ax.set_ylim(-1.5, 1.5)
    ax.axis("off")
    plt.tight_layout()
    
    # Save with appropriate format settings
    save_path_str = str(save_path)
    if save_path_str.lower().endswith('.pdf'):
        # PDF is vector format, no need for dpi
        fig.savefig(save_path, format='pdf', bbox_inches="tight")
    else:
        # Raster formats (PNG, etc.) use high DPI
        fig.savefig(save_path, dpi=600, bbox_inches="tight")
    
    if show:
        plt.show()
    plt.close(fig)

def generate_plots(stats, plot_dir):
    """
    Generate all plots from conversation statistics.

    Args:
        stats (dict): Statistics dictionary with keys like 'turn_distribution', etc.
        plot_dir (str): Directory to save plots.
    """
    os.makedirs(plot_dir, exist_ok=True)
    sns.set_style("whitegrid")
    plt.rcParams.update({'font.size': 11})

    # Helper function to calculate mean and median from Counter
    def calculate_stats_from_counter(counter):
        """Calculate mean and median from a Counter {value: frequency}."""
        if not counter:
            return 0.0, 0.0
        
        # Create list of values repeated by frequency
        values = []
        for val, freq in counter.items():
            values.extend([val] * freq)
        
        if not values:
            return 0.0, 0.0
        
        mean = np.mean(values)
        median = np.median(values)
        return mean, median

    # Bar plots
    color_turns = "#A0C4E8"
    color_steps_turn = "#B8E0C5"
    color_steps_conv = "#ED9AF5"
    color_mean = "#E11313"
    color_median = "#1345EC"

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))

    # Turns per Conversation
    turns = sorted(stats['turn_distribution'].keys())
    counts1 = [stats['turn_distribution'][t] for t in turns]
    
    # Calculate mean and median for turns per conversation
    mean_turns, median_turns = calculate_stats_from_counter(stats['turn_distribution'])
    
    axes[0].bar(turns, counts1, color=color_turns, edgecolor="white", linewidth=0.8)
    # Add mean line (vertical at x = mean_turns)
    axes[0].axvline(x=mean_turns, color=color_mean, linestyle='--', linewidth=2, alpha=0.8, label=f'Mean: {mean_turns:.2f}')
    # Add median line (vertical at x = median_turns)
    axes[0].axvline(x=median_turns, color=color_median, linestyle='--', linewidth=2, alpha=0.8, label=f'Median: {median_turns:.1f}')
    
    axes[0].set_title('(a) Turns per Conversation', fontsize=18, pad=12)
    axes[0].set_xlabel('Number of Turns', fontsize=14)
    axes[0].set_ylabel('Number of Conversations', fontsize=14)
    axes[0].tick_params(axis='both', which='major', labelsize=12)
    axes[0].xaxis.set_major_locator(MaxNLocator(integer=True))
    axes[0].legend(loc='upper right', fontsize=10)
    
    for i, v in enumerate(counts1):
        if v > 0:
            axes[0].text(turns[i], v + max(counts1)*0.01, str(v), ha='center', va='bottom', fontsize=11)

    # Steps per Turn
    steps_turn = sorted(stats['tool_calls_per_turn_distribution'].keys())
    counts2 = [stats['tool_calls_per_turn_distribution'][s] for s in steps_turn]
    
    # Calculate mean and median for steps per turn
    mean_steps_turn, median_steps_turn = calculate_stats_from_counter(stats['tool_calls_per_turn_distribution'])
    
    axes[1].bar(steps_turn, counts2, color=color_steps_turn, edgecolor="white", linewidth=0.8)
    # Add mean line (vertical at x = mean_steps_turn)
    axes[1].axvline(x=mean_steps_turn, color=color_mean, linestyle='--', linewidth=2, alpha=0.8, label=f'Mean: {mean_steps_turn:.2f}')
    # Add median line (vertical at x = median_steps_turn)
    axes[1].axvline(x=median_steps_turn, color=color_median, linestyle='--', linewidth=2, alpha=0.8, label=f'Median: {median_steps_turn:.1f}')
    
    axes[1].set_title('(b) Steps per Turn', fontsize=18, pad=12)
    axes[1].set_xlabel('Number of Steps (Tool Calls)', fontsize=14)
    axes[1].set_ylabel('Number of Turns', fontsize=14)
    axes[1].tick_params(axis='both', which='major', labelsize=12)
    axes[1].xaxis.set_major_locator(MaxNLocator(integer=True))
    axes[1].legend(loc='upper right', fontsize=10)
    
    for i, v in enumerate(counts2):
        if v > 0:
            axes[1].text(steps_turn[i], v + max(counts2)*0.01, str(v), ha='center', va='bottom', fontsize=11)

    # Steps per Conversation
    steps_conv = sorted(stats['steps_per_conversation_distribution'].keys())
    counts3 = [stats['steps_per_conversation_distribution'][s] for s in steps_conv]
    
    # Calculate mean and median for steps per conversation
    mean_steps_conv, median_steps_conv = calculate_stats_from_counter(stats['steps_per_conversation_distribution'])
    
    axes[2].bar(steps_conv, counts3, color=color_steps_conv, edgecolor="white", linewidth=0.8)
    # Add mean line (vertical at x = mean_steps_conv)
    axes[2].axvline(x=mean_steps_conv, color=color_mean, linestyle='--', linewidth=2, alpha=0.8, label=f'Mean: {mean_steps_conv:.2f}')
    # Add median line (vertical at x = median_steps_conv)
    axes[2].axvline(x=median_steps_conv, color=color_median, linestyle='--', linewidth=2, alpha=0.8, label=f'Median: {median_steps_conv:.1f}')
    
    axes[2].set_title('(c) Steps per Conversation', fontsize=18, pad=12)
    axes[2].set_xlabel('Total Steps (Tool Calls)', fontsize=14)
    axes[2].set_ylabel('Number of Conversations', fontsize=14)
    axes[2].tick_params(axis='both', which='major', labelsize=12)
    axes[2].xaxis.set_major_locator(MaxNLocator(integer=True))
    axes[2].legend(loc='upper right', fontsize=10)
    
    for i, v in enumerate(counts3):
        if v > 0 and i % 2 == 0:
            axes[2].text(steps_conv[i], v + max(counts3)*0.01, str(v), ha='center', va='bottom', fontsize=10)

    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'data_statistic.png'), dpi=600, bbox_inches='tight')
    plt.close()

    # ================================
    # REPLACED SCATTER PLOT WITH BOX PLOT + TREND LINE
    # ================================
    if stats.get('node_accuracy_vs_length') and len(stats['node_accuracy_vs_length']) > 0:
        node_data = stats['node_accuracy_vs_length']
        
        # Create DataFrame for easier manipulation
        import pandas as pd
        df = pd.DataFrame(node_data)
        
        # Filter out any rows with missing accuracy
        df = df[df['accuracy'].notna()]
        
        if not df.empty:
            fig, ax = plt.subplots(figsize=(12, 7))
            
            # Create box plot - one box per tool call length
            tool_lengths = sorted(df['tool_call_length'].unique())
            box_data = [df[df['tool_call_length'] == length]['accuracy'].values for length in tool_lengths]
            
            boxes = ax.boxplot(box_data, positions=tool_lengths, widths=0.6,
                            patch_artist=True, showfliers=False,
                            medianprops={'color': 'black', 'linewidth': 1.5},
                            boxprops={'facecolor': '#4DA6FF', 'alpha': 0.7, 'linewidth': 1.2},
                            whiskerprops={'linewidth': 1.2},
                            capprops={'linewidth': 1.2})
            
            # Add mean trend line
            means = [df[df['tool_call_length'] == length]['accuracy'].mean() for length in tool_lengths]
            ax.plot(tool_lengths, means, 'o-', color='#FF6B6B', linewidth=2.5, markersize=8,
                    markerfacecolor='#FF6B6B', markeredgecolor='white', markeredgewidth=1.5,
                    label=f'Mean Accuracy (n={len(df)})')
            
            # Add sample size annotations
            for i, length in enumerate(tool_lengths):
                n = len(df[df['tool_call_length'] == length])
                ax.text(length, 0.05, f'n={n}', ha='center', va='bottom', 
                    fontsize=10, bbox=dict(facecolor='white', alpha=0.8, edgecolor='#4DA6FF', boxstyle='round,pad=0.3'))
            
            # Styling and labels
            ax.set_xlabel('Number of Tool Calls per Turn', fontsize=14, fontweight='bold', labelpad=10)
            ax.set_ylabel('Accuracy (pass_k_accuracy)', fontsize=14, fontweight='bold', labelpad=10)
            ax.set_title('Tool Call Length vs. Accuracy Distribution', fontsize=16, fontweight='bold', pad=20)
            ax.set_ylim(-0.05, 1.05)
            ax.set_xticks(tool_lengths)
            ax.set_xticklabels([str(int(x)) for x in tool_lengths], fontsize=12)
            ax.grid(True, linestyle='--', alpha=0.7, axis='y')
            ax.legend(loc='upper right', fontsize=12)
            
            # Add correlation coefficient annotation
            if len(tool_lengths) > 1:
                correlation = df['tool_call_length'].corr(df['accuracy'])
                trend = "negative" if correlation < 0 else "positive"
                ax.annotate(f'Correlation: {correlation:.3f} ({trend})', 
                        xy=(0.05, 0.92), xycoords='axes fraction',
                        bbox=dict(boxstyle="round,pad=0.3", fc="yellow", ec="black", alpha=0.8),
                        fontsize=12, fontweight='bold')
            
            # Add insight annotation if correlation is significant
            if correlation < -0.3:
                ax.annotate('Longer tool sequences\nshow reduced accuracy', 
                        xy=(0.7, 0.8), xycoords='axes fraction',
                        arrowprops=dict(arrowstyle='->', color='red', lw=1.5),
                        bbox=dict(boxstyle="round,pad=0.3", fc="lightyellow", ec="orange", alpha=0.9),
                        fontsize=11, fontweight='bold', color='darkred')
            
            plt.tight_layout()
            plt.savefig(os.path.join(plot_dir, 'accuracy_vs_tool_call_length.png'), dpi=600, bbox_inches='tight')
            plt.close(fig)
            
            # Print summary statistics to console
            print("\n" + "="*60)
            print("TOOL CALL LENGTH vs ACCURACY ANALYSIS")
            print("="*60)
            summary_df = df.groupby('tool_call_length')['accuracy'].agg(
                mean='mean', 
                median='median',
                std='std',
                count='count'
            ).round(4)
            print(summary_df.to_string())
            print(f"\nOverall correlation: {correlation:.4f}")
            print("="*60)
        else:
            print("[WARNING] No valid accuracy data available after filtering NaN values.")
    else:
        print("[WARNING] No node accuracy data available for visualization.")

    # ================================
    # SUNBURST PLOT
    # ================================
    # Build reverse mapping: MCP → Domain
    mcp_to_domain = {}
    for domain, mcps in DOMAIN_TO_MCP.items():
        for mcp in mcps:
            mcp_to_domain[mcp] = domain

    # Aggregate counts by domain and list all MCP occurrences
    domain_counts = Counter()
    domain_mcp_lists = {domain: [] for domain in DOMAIN_TO_MCP}
    domain_mcp_lists["Other"] = []

    for mcp, count in stats['mcp_server_distribution'].items():
        domain = mcp_to_domain.get(mcp, "Other")
        domain_counts[domain] += count
        domain_mcp_lists[domain].extend([mcp] * count)

    # Sort domains by count (descending)
    sorted_domains = [d for d, _ in domain_counts.most_common() if domain_counts[d] > 0]

    # Build sunburst input
    sunburst_data = OrderedDict()
    for domain in sorted_domains:
        if domain_counts[domain] > 0:
            sunburst_data[domain] = domain_mcp_lists[domain]

    # Assign colors
    num_domains = len(sorted_domains)
    if num_domains > 0:
        colors = sns.color_palette("husl", num_domains).as_hex()
        domain_colors = {domain: colors[i] for i, domain in enumerate(sorted_domains)}
    else:
        domain_colors = {}

    # Generate sunburst
    plot_sunburst(
        raw_topics=sunburst_data,
        base_colors=domain_colors,
        save_path=os.path.join(plot_dir, 'domain_sunburst.png'),
        font_family=plt.rcParams['font.family'],
        show=False
    )