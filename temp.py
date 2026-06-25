import matplotlib.pyplot as plt
import numpy as np
import os

# ==========================================
# 1. DATA ORGANIZATION
# ==========================================
methods = [
    'GRASP Run 4', 'GRASP Run 7', 'GRASP Run 22', 'Composite Greedy',
    'Pure Betweenness', 'Penalized Betweenness', 'Degree Centrality', 'PageRank'
]

# Formatting names for safe file saving
file_names = [
    'grasp_4', 'grasp_7', 'grasp_22', 'composite_greedy',
    'pure_betweenness', 'penalized_betweenness', 'degree_centrality', 'pagerank'
]

# Metrics ordered to group related items
cov_1hop = [34.22, 36.93, 35.77, 35.53, 35.01, 33.81, 32.76, 34.98]
cov_2hop = [88.15, 87.85, 88.58, 88.44, 86.36, 85.17, 76.50, 79.53]
econ_1hop = [89.50, 89.31, 89.05, 88.52, 89.03, 84.94, 88.86, 88.99]
econ_2hop = [99.28, 99.13, 99.28, 99.26, 99.11, 98.82, 97.34, 97.39]
penalty = [0.16, 0.13, 0.16, 0.16, 0.12, 0.20, 0.19, 0.16]
res_1hop = [2.83, 2.95, 2.98, 2.98, 2.69, 2.92, 2.39, 2.45]
res_2hop = [1.96, 2.92, 2.10, 1.58, 2.13, 2.92, 1.05, 1.81]

# Setup Output Directory
output_dir = 'ppt_slides'
os.makedirs(output_dir, exist_ok=True)


# ==========================================
# 2. HELPER FUNCTION
# ==========================================
def autolabel(rects, ax, fmt='{:.2f}', is_percent=False):
    """Attach a text label above each column."""
    suffix = "%" if is_percent else ""
    for rect in rects:
        height = rect.get_height()
        ax.annotate(f"{fmt.format(height)}{suffix}",
                    xy=(rect.get_x() + rect.get_width() / 2, height),
                    xytext=(0, 5),  # 5 points vertical offset
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=12, fontweight='bold')


# ==========================================
# 3. GENERATE 8 SEPARATE IMAGES
# ==========================================
for i, method in enumerate(methods):
    # Create a wide 16:9 figure with 3 subplots (scaled to 4:1:2 ratio based on bar count)
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(16, 7), gridspec_kw={'width_ratios': [4, 1, 2]})
    fig.suptitle(f"Strategy Profile: {method}", fontsize=22, fontweight='bold', y=0.98)

    # ----------------------------------------
    # Block 1: Coverage (4 Columns)
    # ----------------------------------------
    cov_labels = ['Base 1-Hop', 'Base 2-Hop', 'Econ 1-Hop', 'Econ 2-Hop']
    cov_values = [cov_1hop[i], cov_2hop[i], econ_1hop[i], econ_2hop[i]]
    cov_colors = ['skyblue', 'royalblue', 'mediumseagreen', 'gold']

    rects1 = ax1.bar(cov_labels, cov_values, color=cov_colors, edgecolor='dimgrey', width=0.6)
    ax1.set_title("Network & Economic Coverage", fontsize=14, fontweight='bold')
    ax1.set_ylim(0, 110)  # Locked Y-axis across all charts
    ax1.set_ylabel("Global Coverage (%)", fontsize=12)
    ax1.grid(axis='y', linestyle='--', alpha=0.7)
    autolabel(rects1, ax1, is_percent=True)

    # ----------------------------------------
    # Block 2: Routing Efficiency (1 Column)
    # ----------------------------------------
    rects2 = ax2.bar(['Penalty'], [penalty[i]], color='coral', edgecolor='darkred', width=0.5)
    ax2.set_title("Efficiency", fontsize=14, fontweight='bold')
    ax2.set_ylim(0, 0.25)  # Locked Y-axis across all charts
    ax2.set_ylabel("+ Added Flights per Trip", fontsize=12)
    ax2.grid(axis='y', linestyle='--', alpha=0.7)
    autolabel(rects2, ax2, fmt='+{:.2f}')

    # ----------------------------------------
    # Block 3: Resilience (2 Columns)
    # ----------------------------------------
    res_labels = ['1-Hop Drop', '2-Hop Drop']
    res_values = [res_1hop[i], res_2hop[i]]
    res_colors = ['lightgreen', 'forestgreen']

    rects3 = ax3.bar(res_labels, res_values, color=res_colors, edgecolor='darkgreen', width=0.5)
    ax3.set_title("Worst-Case Failure Drop", fontsize=14, fontweight='bold')
    ax3.set_ylim(0, 3.5)  # Locked Y-axis across all charts
    ax3.set_ylabel("Coverage Loss (%)", fontsize=12)
    ax3.grid(axis='y', linestyle='--', alpha=0.7)
    autolabel(rects3, ax3, is_percent=True)

    # ----------------------------------------
    # Formatting & Saving
    # ----------------------------------------
    # Clean up tick label sizing
    for ax in [ax1, ax2, ax3]:
        ax.tick_params(axis='x', labelsize=11)

    plt.tight_layout(pad=3.0)

    # Save the file
    filepath = os.path.join(output_dir, f"{file_names[i]}_slide.png")
    plt.savefig(filepath, dpi=300, bbox_inches='tight')  # High DPI for crisp PPT rendering
    plt.close(fig)  # Close memory so the next loop runs clean

print(f"Success! 8 high-resolution 16:9 slide images have been saved to the '{output_dir}' folder.")