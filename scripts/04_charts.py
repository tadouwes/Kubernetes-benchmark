"""
NAVIGARA-ALIGNED BENCHMARK CHARTS
==================================
5 dimensions: Output, Quality, Velocity, Alignment, AI Impact
Super simple, one chart per dimension.
"""

import json, os, statistics
from datetime import datetime
from collections import defaultdict
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(ROOT, 'data', 'k8s_benchmark_data.json')
CHARTS_DIR = os.path.join(ROOT, 'charts')

with open(DATA_FILE) as f:
    data = json.load(f)

pr = data['pr_metrics']
commits = data['commits']
contributors = data['contributors']
releases = data['releases']

os.makedirs(CHARTS_DIR, exist_ok=True)

# Style
BG = '#0F172A'
CARD = '#1E293B'
WHITE = '#F8FAFC'
MUTED = '#94A3B8'
CYAN = '#06B6D4'
PURPLE = '#8B5CF6'
GREEN = '#10B981'
AMBER = '#F59E0B'
RED = '#EF4444'
GRID = '#334155'

def setup(fig, ax, title=''):
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(CARD)
    ax.tick_params(colors=WHITE, labelsize=10)
    ax.grid(True, alpha=0.12, color=MUTED)
    for s in ['top','right']: ax.spines[s].set_visible(False)
    for s in ['left','bottom']: ax.spines[s].set_color(GRID)
    if title:
        ax.set_title(title, color=WHITE, fontsize=16, fontweight='bold', pad=15)


# ============================================================
# 1. CODING OUTPUT — simple bar: PRs per bucket + total commits
# ============================================================
lead_times = [p['lead_time_hours']/24 for p in pr if p.get('lead_time_hours')]

fig, ax = plt.subplots(figsize=(9, 4.5))

categories = ['Same day', '1-7 days', '7-30 days', '30+ days']
counts = [
    sum(1 for lt in lead_times if lt < 1),
    sum(1 for lt in lead_times if 1 <= lt < 7),
    sum(1 for lt in lead_times if 7 <= lt < 30),
    sum(1 for lt in lead_times if lt >= 30),
]
colors = [GREEN, CYAN, AMBER, RED]
total = sum(counts)

bars = ax.bar(categories, counts, color=colors, alpha=0.9, width=0.5, edgecolor=CARD)
for bar, count in zip(bars, counts):
    pct = count / total * 100
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1.5,
            f'{count}  ({pct:.0f}%)', ha='center', color=WHITE, fontsize=12, fontweight='bold')

setup(fig, ax, f'Coding Output: {total} PRs Merged')
ax.set_ylabel('PRs', color=WHITE, fontsize=11)

plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, '01_output.png'), dpi=200, bbox_inches='tight')
plt.close()
print("  ✓ 01_output.png")


# ============================================================
# 2. QUALITY — review engagement proxy
# ============================================================
fig, ax = plt.subplots(figsize=(9, 4.5))

# Since we don't have review_comments for most PRs, use lead time as quality proxy:
# fast merges with no review = potential rubber-stamping
# We can show: what % merged same day (possible rubber stamps) vs reviewed
same_day = sum(1 for lt in lead_times if lt < 1)
reviewed = sum(1 for lt in lead_times if 1 <= lt < 30)  
stale = sum(1 for lt in lead_times if lt >= 30)

labels = ['< 1 day\n(fast merge)', '1-30 days\n(likely reviewed)', '30+ days\n(long cycle)']
vals = [same_day, reviewed, stale]
colors_q = [AMBER, GREEN, RED]

bars = ax.barh(labels, vals, color=colors_q, alpha=0.9, height=0.45, edgecolor=CARD)
for bar, val in zip(bars, vals):
    pct = val / total * 100
    ax.text(bar.get_width() + 1.5, bar.get_y() + bar.get_height()/2,
            f'{val}  ({pct:.0f}%)', va='center', color=WHITE, fontsize=13, fontweight='bold')

setup(fig, ax, 'Quality: Time in Review')
ax.set_xlabel('PRs', color=WHITE, fontsize=11)
ax.invert_yaxis()

plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, '02_quality.png'), dpi=200, bbox_inches='tight')
plt.close()
print("  ✓ 02_quality.png")


# ============================================================
# 3. VELOCITY (complexity proxy) — contributor concentration
# ============================================================
fig, ax = plt.subplots(figsize=(9, 4.5))

# Filter out bots
human_contributors = [c for c in contributors if 'bot' not in c['login'].lower() and 'robot' not in c['login'].lower()]
bot_contributors = [c for c in contributors if 'bot' in c['login'].lower() or 'robot' in c['login'].lower()]

human_total = sum(c['contributions'] for c in human_contributors)
bot_total = sum(c['contributions'] for c in bot_contributors)

top5 = human_contributors[:5]
top5_total = sum(c['contributions'] for c in top5)
rest_total = human_total - top5_total

labels = [c['login'][:12] for c in top5] + ['Others', 'Bots']
vals = [c['contributions'] for c in top5] + [rest_total, bot_total]
colors_v = [CYAN]*5 + [MUTED, AMBER]

bars = ax.bar(labels, vals, color=colors_v, alpha=0.9, width=0.55, edgecolor=CARD)
for bar, val in zip(bars, vals):
    if val > 0:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                str(val), ha='center', color=WHITE, fontsize=11, fontweight='bold')

setup(fig, ax, f'Velocity: Who Drives the Work?')
ax.set_ylabel('Commits', color=WHITE, fontsize=11)
plt.xticks(rotation=30, ha='right')

plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, '03_velocity.png'), dpi=200, bbox_inches='tight')
plt.close()
print("  ✓ 03_velocity.png")


# ============================================================
# 4. ALIGNMENT — can't measure, placeholder
# ============================================================
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis('off')
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)

# Big question mark
ax.text(5, 3.8, '?', ha='center', va='center', fontsize=120, 
        color=AMBER, fontweight='bold', alpha=0.3, fontfamily='sans-serif')

ax.text(5, 2.5, 'Alignment', ha='center', va='center', fontsize=24,
        color=WHITE, fontweight='bold', fontfamily='sans-serif')

ax.text(5, 1.8, 'Is engineering effort connected to business goals?', ha='center', va='center',
        fontsize=13, color=MUTED, fontfamily='sans-serif')

ax.text(5, 1.0, 'Cannot measure from GitHub API alone.\nRequires mapping commits to strategic priorities.', 
        ha='center', va='center', fontsize=11, color=AMBER, fontfamily='sans-serif', style='italic')

plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, '04_alignment.png'), dpi=200, bbox_inches='tight')
plt.close()
print("  ✓ 04_alignment.png")


# ============================================================
# 5. AI IMPACT — can't measure, placeholder
# ============================================================
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis('off')
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)

ax.text(5, 3.8, '?', ha='center', va='center', fontsize=120,
        color=PURPLE, fontweight='bold', alpha=0.3, fontfamily='sans-serif')

ax.text(5, 2.5, 'AI Impact', ha='center', va='center', fontsize=24,
        color=WHITE, fontweight='bold', fontfamily='sans-serif')

ax.text(5, 1.8, 'Is AI accelerating delivery or just increasing volume?', ha='center', va='center',
        fontsize=13, color=MUTED, fontfamily='sans-serif')

ax.text(5, 1.0, 'Cannot measure without before-and-after baselines.\nRequires tracking which commits used AI tools.', 
        ha='center', va='center', fontsize=11, color=PURPLE, fontfamily='sans-serif', style='italic')

plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, '05_ai_impact.png'), dpi=200, bbox_inches='tight')
plt.close()
print("  ✓ 05_ai_impact.png")

print("\n✓ All v3 charts saved")
PYEOF