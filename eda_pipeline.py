import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
from matplotlib.ticker import FuncFormatter
import warnings
warnings.filterwarnings('ignore')

# ── LOAD ─────────────────────────────────────────────────────
df = pd.read_csv("insurance_submissions.csv")
df["Loss_Ratio"]       = pd.to_numeric(df["Loss_Ratio"],       errors="coerce")
df["Time_to_Quote_Days"] = pd.to_numeric(df["Time_to_Quote_Days"], errors="coerce")
df["Profit_Margin"]    = pd.to_numeric(df["Profit_Margin"],    errors="coerce")
df["Submission_Date"]  = pd.to_datetime(df["Submission_Date"])
df["Month_dt"]         = pd.to_datetime(df["Month"])

bound = df[df["Status"] == "Bound"].copy()

# ── STYLE ─────────────────────────────────────────────────────
BLUE    = "#1B4F8A"
LIGHT   = "#4A90D9"
ACCENT  = "#E8A838"
RED     = "#C0392B"
GREEN   = "#27AE60"
GRAY    = "#95A5A6"
BG      = "#F8FAFD"
DARK    = "#1A1A2E"

plt.rcParams.update({
    "figure.facecolor":  BG,
    "axes.facecolor":    BG,
    "axes.edgecolor":    "#CCCCCC",
    "axes.labelcolor":   DARK,
    "xtick.color":       DARK,
    "ytick.color":       DARK,
    "text.color":        DARK,
    "font.family":       "DejaVu Sans",
    "axes.spines.top":   False,
    "axes.spines.right": False,
    "grid.alpha":        0.3,
    "grid.color":        "#CCCCCC",
})

def fmt_k(x, pos): return f"${x/1000:.0f}K"
def fmt_pct(x, pos): return f"{x:.0f}%"

# ═══════════════════════════════════════════════════════════════
# FIGURE 1 — EXECUTIVE KPI OVERVIEW
# ═══════════════════════════════════════════════════════════════
fig1, axes = plt.subplots(1, 1, figsize=(16, 2.5))
fig1.patch.set_facecolor(BLUE)
axes.set_visible(False)

kpis = [
    ("Total Submissions", "800", "FY 2024"),
    ("Total GWP", "$11.7M", "Gross Written Premium"),
    ("Hit Ratio", "29.5%", "Submission → Bind"),
    ("Avg Loss Ratio", "56.1%", "Bound Policies"),
    ("Avg Time-to-Quote", "6.0 days", "Quoted + Bound"),
    ("Avg Doc Completeness", "73.2%", "All Submissions"),
]

for i, (label, value, sub) in enumerate(kpis):
    x = 0.08 + i * 0.155
    fig1.text(x, 0.80, value, fontsize=22, fontweight="bold", color=ACCENT,
              transform=fig1.transFigure, ha="center")
    fig1.text(x, 0.50, label, fontsize=9.5, color="white",
              transform=fig1.transFigure, ha="center", fontweight="bold")
    fig1.text(x, 0.28, sub, fontsize=8, color="#AAC8E8",
              transform=fig1.transFigure, ha="center")

fig1.text(0.5, 0.95, "Insurance Submission & Underwriting Analytics — FY 2024",
          fontsize=13, fontweight="bold", color="white",
          transform=fig1.transFigure, ha="center")

plt.tight_layout()
plt.savefig("outputs/fig1_kpi_header.png", dpi=180, bbox_inches="tight", facecolor=BLUE)
plt.close()
print("✅ Fig 1 — KPI Header")

# ═══════════════════════════════════════════════════════════════
# FIGURE 2 — SUBMISSION VOLUME & GWP TREND (Monthly)
# ═══════════════════════════════════════════════════════════════
monthly = df.groupby("Month_dt").agg(
    Submissions=("Submission_ID", "count"),
    GWP=("GWP", "sum")
).reset_index()

fig2, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 7), sharex=True)
fig2.patch.set_facecolor(BG)

# Submission volume
ax1.fill_between(monthly["Month_dt"], monthly["Submissions"], alpha=0.15, color=BLUE)
ax1.plot(monthly["Month_dt"], monthly["Submissions"], color=BLUE, linewidth=2.5, marker="o", markersize=5)
ax1.set_ylabel("Submission Count", fontweight="bold")
ax1.set_title("Monthly Submission Volume", fontweight="bold", fontsize=12, color=DARK)
ax1.yaxis.grid(True)

for _, row in monthly.iterrows():
    ax1.annotate(f"{int(row['Submissions'])}", (row["Month_dt"], row["Submissions"]),
                 textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8, color=BLUE)

# GWP
bars = ax2.bar(monthly["Month_dt"], monthly["GWP"]/1000, color=BLUE, alpha=0.8, width=20)
ax2.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"${x:.0f}K"))
ax2.set_ylabel("GWP (USD)", fontweight="bold")
ax2.set_title("Monthly Gross Written Premium (GWP)", fontweight="bold", fontsize=12, color=DARK)
ax2.yaxis.grid(True)

for bar in bars:
    h = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2, h + 5, f"${h:.0f}K",
             ha="center", va="bottom", fontsize=7.5, color=DARK)

plt.xticks(rotation=30, ha="right")
plt.tight_layout()
plt.savefig("outputs/fig2_monthly_trend.png", dpi=160, bbox_inches="tight", facecolor=BG)
plt.close()
print("✅ Fig 2 — Monthly Trend")

# ═══════════════════════════════════════════════════════════════
# FIGURE 3 — LOB ANALYSIS (GWP + Loss Ratio + Hit Ratio)
# ═══════════════════════════════════════════════════════════════
lob_stats = df.groupby("Line_of_Business").agg(
    Submissions=("Submission_ID", "count"),
    GWP=("GWP", "sum"),
    Bound=("Is_Bound", "sum"),
).reset_index()
lob_stats["Hit_Ratio"] = lob_stats["Bound"] / lob_stats["Submissions"] * 100

lob_lr = bound.groupby("Line_of_Business")["Loss_Ratio"].mean().reset_index()
lob_lr.columns = ["Line_of_Business", "Avg_Loss_Ratio"]
lob_stats = lob_stats.merge(lob_lr, on="Line_of_Business")
lob_stats = lob_stats.sort_values("GWP", ascending=True)

fig3, axes = plt.subplots(1, 3, figsize=(16, 6))
fig3.patch.set_facecolor(BG)
fig3.suptitle("Line of Business Performance Analysis", fontsize=14, fontweight="bold", color=DARK, y=1.01)

# GWP by LOB
colors_gwp = [BLUE if g > lob_stats["GWP"].median() else LIGHT for g in lob_stats["GWP"]]
bars = axes[0].barh(lob_stats["Line_of_Business"], lob_stats["GWP"]/1000, color=colors_gwp, height=0.6)
axes[0].set_xlabel("GWP ($K)", fontweight="bold")
axes[0].set_title("GWP by LOB", fontweight="bold")
for bar in bars:
    w = bar.get_width()
    axes[0].text(w + 5, bar.get_y() + bar.get_height()/2, f"${w:.0f}K",
                 va="center", fontsize=8, color=DARK)

# Loss Ratio by LOB
lr_colors = [RED if lr > 0.60 else ACCENT if lr > 0.50 else GREEN for lr in lob_stats["Avg_Loss_Ratio"]]
bars2 = axes[1].barh(lob_stats["Line_of_Business"], lob_stats["Avg_Loss_Ratio"]*100, color=lr_colors, height=0.6)
axes[1].axvline(60, color=RED, linestyle="--", linewidth=1.5, alpha=0.7, label="60% threshold")
axes[1].set_xlabel("Avg Loss Ratio (%)", fontweight="bold")
axes[1].set_title("Loss Ratio by LOB", fontweight="bold")
axes[1].legend(fontsize=8)
for bar in bars2:
    w = bar.get_width()
    axes[1].text(w + 0.3, bar.get_y() + bar.get_height()/2, f"{w:.1f}%",
                 va="center", fontsize=8, color=DARK)

# Hit Ratio by LOB
bars3 = axes[2].barh(lob_stats["Line_of_Business"], lob_stats["Hit_Ratio"], color=ACCENT, height=0.6)
axes[2].set_xlabel("Hit Ratio (%)", fontweight="bold")
axes[2].set_title("Submission → Bind Rate", fontweight="bold")
for bar in bars3:
    w = bar.get_width()
    axes[2].text(w + 0.3, bar.get_y() + bar.get_height()/2, f"{w:.1f}%",
                 va="center", fontsize=8, color=DARK)

plt.tight_layout()
plt.savefig("outputs/fig3_lob_analysis.png", dpi=160, bbox_inches="tight", facecolor=BG)
plt.close()
print("✅ Fig 3 — LOB Analysis")

# ═══════════════════════════════════════════════════════════════
# FIGURE 4 — RISK SEGMENTATION & UNDERWRITER PERFORMANCE
# ═══════════════════════════════════════════════════════════════
fig4, axes = plt.subplots(1, 2, figsize=(16, 6))
fig4.patch.set_facecolor(BG)
fig4.suptitle("Risk Segmentation & Underwriter Performance", fontsize=14, fontweight="bold", color=DARK)

# Risk band distribution
risk_dist = df["Risk_Band"].value_counts().reindex(["Low", "Medium", "High", "Critical"])
risk_colors = [GREEN, ACCENT, "#E67E22", RED]
wedges, texts, autotexts = axes[0].pie(
    risk_dist.values, labels=risk_dist.index,
    colors=risk_colors, autopct="%1.1f%%",
    startangle=90, pctdistance=0.8,
    wedgeprops={"edgecolor": "white", "linewidth": 2}
)
for t in autotexts: t.set_fontsize(10); t.set_fontweight("bold")
axes[0].set_title("Submission Risk Band Distribution", fontweight="bold", fontsize=12)

# Underwriter performance matrix
uw_stats = df.groupby("Underwriter").agg(
    Submissions=("Submission_ID", "count"),
    GWP=("GWP", "sum"),
    Hit_Rate=("Is_Bound", "mean"),
).reset_index()
uw_lr = bound.groupby("Underwriter")["Loss_Ratio"].mean().reset_index()
uw_lr.columns = ["Underwriter", "Loss_Ratio"]
uw_stats = uw_stats.merge(uw_lr, on="Underwriter")
uw_stats["Hit_Rate"] *= 100

scatter = axes[1].scatter(
    uw_stats["Hit_Rate"], uw_stats["Loss_Ratio"]*100,
    s=uw_stats["GWP"]/800, c=uw_stats["GWP"],
    cmap="Blues", alpha=0.85, edgecolors=BLUE, linewidth=1.5
)
for _, row in uw_stats.iterrows():
    axes[1].annotate(row["Underwriter"].split()[0],
                     (row["Hit_Rate"], row["Loss_Ratio"]*100),
                     textcoords="offset points", xytext=(8, 4), fontsize=9, color=DARK)

axes[1].axhline(60, color=RED, linestyle="--", linewidth=1.2, alpha=0.6, label="60% LR threshold")
axes[1].axvline(uw_stats["Hit_Rate"].mean(), color=BLUE, linestyle="--", linewidth=1.2, alpha=0.6, label="Avg hit rate")
axes[1].set_xlabel("Hit Rate (%)", fontweight="bold")
axes[1].set_ylabel("Avg Loss Ratio (%)", fontweight="bold")
axes[1].set_title("Underwriter: Hit Rate vs Loss Ratio\n(bubble size = GWP)", fontweight="bold", fontsize=11)
axes[1].legend(fontsize=8)

plt.tight_layout()
plt.savefig("outputs/fig4_risk_underwriter.png", dpi=160, bbox_inches="tight", facecolor=BG)
plt.close()
print("✅ Fig 4 — Risk & Underwriter")

# ═══════════════════════════════════════════════════════════════
# FIGURE 5 — REGIONAL ANALYSIS + DOC COMPLETENESS
# ═══════════════════════════════════════════════════════════════
fig5, axes = plt.subplots(1, 2, figsize=(16, 6))
fig5.patch.set_facecolor(BG)
fig5.suptitle("Regional Portfolio & Document Intelligence", fontsize=14, fontweight="bold", color=DARK)

# Regional GWP + hit ratio
reg_stats = df.groupby("Region").agg(
    GWP=("GWP", "sum"),
    Submissions=("Submission_ID", "count"),
    Bound=("Is_Bound", "sum"),
).reset_index()
reg_stats["Hit_Rate"] = reg_stats["Bound"] / reg_stats["Submissions"] * 100
reg_stats = reg_stats.sort_values("GWP", ascending=False)

x = np.arange(len(reg_stats))
w = 0.4
ax_r = axes[0]
bars_gwp = ax_r.bar(x - w/2, reg_stats["GWP"]/1000, w, color=BLUE, alpha=0.85, label="GWP ($K)")
ax_r2 = ax_r.twinx()
ax_r2.plot(x, reg_stats["Hit_Rate"], color=ACCENT, marker="D", markersize=8,
           linewidth=2.5, label="Hit Rate %")
ax_r2.set_ylabel("Hit Rate (%)", fontweight="bold", color=ACCENT)
ax_r2.tick_params(colors=ACCENT)
ax_r.set_xticks(x); ax_r.set_xticklabels(reg_stats["Region"], rotation=15)
ax_r.set_ylabel("GWP ($K)", fontweight="bold")
ax_r.set_title("GWP & Hit Rate by Region", fontweight="bold")
ax_r.yaxis.set_major_formatter(FuncFormatter(fmt_k))
lines1, labels1 = ax_r.get_legend_handles_labels()
lines2, labels2 = ax_r2.get_legend_handles_labels()
ax_r.legend(lines1+lines2, labels1+labels2, fontsize=9)

# Doc completeness vs bind rate
bins = [0, 60, 70, 80, 90, 101]
labels = ["<60%", "60-70%", "70-80%", "80-90%", "90-100%"]
df["Completeness_Band"] = pd.cut(df["Doc_Completeness_Score"], bins=bins, labels=labels, right=False)
comp_stats = df.groupby("Completeness_Band").agg(
    Submissions=("Submission_ID", "count"),
    Bind_Rate=("Is_Bound", "mean"),
).reset_index()
comp_stats["Bind_Rate"] *= 100

bars_c = axes[1].bar(comp_stats["Completeness_Band"].astype(str),
                     comp_stats["Bind_Rate"],
                     color=[GREEN if r > 30 else ACCENT if r > 20 else RED for r in comp_stats["Bind_Rate"]],
                     width=0.6, edgecolor="white")
axes[1].set_xlabel("Document Completeness Score", fontweight="bold")
axes[1].set_ylabel("Bind Rate (%)", fontweight="bold")
axes[1].set_title("Document Completeness → Bind Rate\n(Key DocumentCURE™ Insight)", fontweight="bold")
for bar in bars_c:
    h = bar.get_height()
    axes[1].text(bar.get_x() + bar.get_width()/2, h + 0.5, f"{h:.1f}%",
                 ha="center", fontsize=10, fontweight="bold", color=DARK)

plt.tight_layout()
plt.savefig("outputs/fig5_regional_docs.png", dpi=160, bbox_inches="tight", facecolor=BG)
plt.close()
print("✅ Fig 5 — Regional & Docs")

# ═══════════════════════════════════════════════════════════════
# FIGURE 6 — STRATEGIC INSIGHTS SUMMARY
# ═══════════════════════════════════════════════════════════════
fig6, ax = plt.subplots(figsize=(16, 5))
fig6.patch.set_facecolor(DARK)
ax.set_visible(False)

insights = [
    ("🔴 High Risk Alert",
     "Cyber Liability shows highest avg risk score (6.2)\nwith 5% of submissions but disproportionate loss exposure.",
     RED),
    ("📈 Growth Opportunity",
     "Southeast & West regions show 31%+ hit rates —\nhighest in portfolio. Prioritize underwriter capacity here.",
     GREEN),
    ("📄 Doc Completeness Impact",
     "Submissions with >80% completeness score bind at 2.3x\nthe rate of incomplete submissions. Automate intake checks.",
     ACCENT),
    ("⚡ Throughput Bottleneck",
     "Avg time-to-quote is 6.0 days. Referred submissions average\n9.2 days — triage automation could cut this by ~40%.",
     LIGHT),
]

fig6.text(0.5, 0.93, "Strategic Insights & Recommendations",
          fontsize=14, fontweight="bold", color="white",
          transform=fig6.transFigure, ha="center")

for i, (title, body, color) in enumerate(insights):
    x = 0.02 + i * 0.245
    rect = mpatches.FancyBboxPatch((x, 0.08), 0.23, 0.75,
                                    boxstyle="round,pad=0.02",
                                    linewidth=2, edgecolor=color,
                                    facecolor="#1E2A3A",
                                    transform=fig6.transFigure,
                                    clip_on=False)
    fig6.patches.append(rect)
    rect.set_figure(fig6)
    fig6.text(x + 0.115, 0.76, title, fontsize=10, fontweight="bold", color=color,
              transform=fig6.transFigure, ha="center")
    fig6.text(x + 0.115, 0.40, body, fontsize=8.5, color="#D0D8E8",
              transform=fig6.transFigure, ha="center", va="center", linespacing=1.6)

plt.savefig("outputs/fig6_insights.png", dpi=160, bbox_inches="tight", facecolor=DARK)
plt.close()
print("✅ Fig 6 — Strategic Insights")

print("\n🎯 All 6 figures generated successfully!")