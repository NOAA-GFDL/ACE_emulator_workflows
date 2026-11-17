import matplotlib.pyplot as plt
import matplotlib.patches as patches

# ---------------------------------------------------------
# 1. Setup Figure and Axes
# ---------------------------------------------------------
fig, ax = plt.subplots(figsize=(14, 6))

# Define colors
color_train = '#4daf4a'       # Green for Training
color_val = '#ff7f00'         # Orange for Validation
color_test = '#e41a1c'        # Red for Testing (New)
color_eval_var = '#377eb8'    # Blue for Ensemble Evaluation
color_eval_gen = '#984ea3'    # Purple for Out-of-Distribution/Generalization

# Define Y-axis positions for our two rows
y_ens1 = 1.2
y_ens2_5 = 0.2
box_height = 0.6

# Training (1850-1989) -> Width: 140 years
ax.add_patch(patches.Rectangle((1850, y_ens1), 140, box_height, 
                               facecolor=color_train, edgecolor='black', alpha=0.9))
ax.text(1850 + 70, y_ens1 + box_height/2, 'Training\n(1850–1989)', 
        ha='center', va='center', color='white', fontweight='bold', fontsize=10)

# Validation (1990-1999) -> Width: 10 years
ax.add_patch(patches.Rectangle((1990, y_ens1), 10, box_height, 
                               facecolor=color_val, edgecolor='black', alpha=0.9))

# Staggered annotation for Validation
ax.annotate('Validation\n(1990–1999)', 
            xy=(1995, y_ens1 + box_height),
            xytext=(1970, y_ens1 + box_height + 0.35),
            ha='center', va='bottom', fontweight='bold', color='black',
            arrowprops=dict(arrowstyle='->', lw=1.5, 
                            connectionstyle="arc3,rad=-0.1"))

# Testing (2000-2014) -> Width: 15 years
ax.add_patch(patches.Rectangle((2000, y_ens1), 15, box_height, 
                               facecolor=color_test, edgecolor='black', alpha=0.9))

# Staggered annotation for Testing - MOVED TEXT UP
ax.annotate('Testing\n(2000–2014)', 
            xy=(2007.5, y_ens1 + box_height),
            xytext=(2010, y_ens1 + box_height + 0.35),
            ha='center', va='bottom', fontweight='bold', color='black',
            arrowprops=dict(arrowstyle='->', lw=1.5, 
                            connectionstyle="arc3,rad=-0.1"))

# Generalization - Ens 1 (2015-2100)
ax.add_patch(patches.Rectangle((2015, y_ens1), 86, box_height, 
                               facecolor=color_eval_gen, edgecolor='black', alpha=0.9))
ax.text(2015 + 43, y_ens1 + box_height/2, 'Generalization Test\n(2015–2100)', 
        ha='center', va='center', color='white', fontweight='bold', fontsize=10)

# Ensemble Spread Evaluation (1850-2014)
ax.add_patch(patches.Rectangle((1850, y_ens2_5), 165, box_height, 
                               facecolor=color_eval_var, edgecolor='black', alpha=0.9))
ax.text(1850 + 82.5, y_ens2_5 + box_height/2, 'Evaluation: Ensemble Spread & Variability\n(1850–2014)', 
        ha='center', va='center', color='white', fontweight='bold', fontsize=10)

# Vertical line at 2014/2015 boundary
ax.axvline(x=2015, color='black', linestyle='--', linewidth=1, ymin=0, ymax=0.9)

# Forcing labels at the top
ax.text(1932, 2.05, 'Historical Forcing', ha='center', va='center', 
        fontsize=12, fontweight='bold', style='italic', 
        bbox=dict(facecolor='white', edgecolor='none', alpha=0.8))

ax.text(2058, 2.05, 'SSP5-8.5 Forcing', ha='center', va='center', 
        fontsize=12, fontweight='bold', style='italic', 
        bbox=dict(facecolor='white', edgecolor='none', alpha=0.8))

# Updated x-ticks
ax.set_xticks([1850, 1900, 1950, 1989, 1999, 2014, 2050, 2100])
ax.tick_params(axis='x', labelsize=11)

ax.set_yticks([y_ens2_5 + box_height/2, y_ens1 + box_height/2])
ax.set_yticklabels(['Ensembles 2–5', 'Ensemble 1'], fontsize=12, fontweight='bold')

ax.set_xlim(1840, 2110)
ax.set_ylim(-0.1, 2.3)

# Clean up spines (remove top, right, and left borders)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_visible(False)
ax.tick_params(axis='y', length=0)

# Title
#ax.set_title("SamudrACE Dataset Partitioning (SPEAR_LO)", 
#             fontsize=14, fontweight='bold', pad=20)

plt.tight_layout()

plt.savefig('Figure_1_Dataset_Partitioning.png', dpi=300, bbox_inches='tight')
