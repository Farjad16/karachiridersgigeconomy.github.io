"""
Phase 2 — Statistical Analysis & Publication-Quality Figures
Gig Economy Rider Survey — Karachi, N=212 (cleaned)
"""

import pandas as pd
import numpy as np
import json, os, warnings
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec

warnings.filterwarnings("ignore")
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.titlesize": 10,
    "axes.labelsize": 9,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "grid.linestyle": "--",
    "figure.dpi": 150,
})

INFILE = r"e:\SurveyNo2\outputs\data_cleaned.csv"
OUTDIR = r"e:\SurveyNo2\outputs"
FIGDIR = r"e:\SurveyNo2\figures"
os.makedirs(FIGDIR, exist_ok=True)

df = pd.read_csv(INFILE)
print(f"Loaded cleaned data: {df.shape}")

# Colour palette (consistent throughout all figures)
PAL = {
    "platform":  "#2C6FBF",
    "employed":  "#E8732A",
    "neutral":   "#7A7A7A",
    "accent":    "#1A9E72",
    "warn":      "#C0392B",
    "light_blue":"#A8C8F0",
    "light_ora": "#F5C49A",
}

results = {}   # will be saved as stats_results.json

# ─────────────────────────────────────────────────────────────────────────────
# FIG 1 — Demographic Overview (2×2 panel)
# ─────────────────────────────────────────────────────────────────────────────
fig = plt.figure(figsize=(10, 7))
gs  = GridSpec(2, 2, figure=fig, hspace=0.40, wspace=0.35)

# 1a Age distribution
ax1 = fig.add_subplot(gs[0, 0])
age_order = ["18–25 years", "26–30 years", "31–40 years", "41–50 years", "51+ years"]
age_counts = df["age_group"].value_counts()
age_counts = age_counts.reindex([a for a in age_order if a in age_counts.index])
bars = ax1.bar(range(len(age_counts)), age_counts.values,
               color=PAL["platform"], edgecolor="white", linewidth=0.8, width=0.65)
ax1.set_xticks(range(len(age_counts)))
ax1.set_xticklabels(age_counts.index, rotation=30, ha="right")
ax1.set_ylabel("Frequency")
ax1.set_title("(a) Age Distribution", loc="left", fontweight="bold")
for b in bars:
    ax1.text(b.get_x() + b.get_width()/2, b.get_height() + 0.5,
             str(int(b.get_height())), ha="center", va="bottom", fontsize=7)

# 1b Education
ax2 = fig.add_subplot(gs[0, 1])
edu_order = [
    "Primary school or less",
    "Middle school completed",
    "Secondary (high) school completed",
    "Intermediate (college) completed",
    "Bachelor's degree or higher",
]
edu_counts = df["education"].value_counts()
edu_short  = {
    "Primary school or less": "Primary",
    "Middle school completed": "Middle",
    "Secondary (high) school completed": "Secondary",
    "Intermediate (college) completed": "Intermediate",
    "Bachelor's degree or higher": "Bachelor+",
}
edu_counts.index = [edu_short.get(i, i) for i in edu_counts.index]
colors_edu = plt.cm.Blues(np.linspace(0.35, 0.85, len(edu_counts)))
wedges, texts, autotexts = ax2.pie(
    edu_counts.values, labels=None, autopct="%1.0f%%",
    colors=colors_edu, startangle=90,
    pctdistance=0.78, wedgeprops=dict(edgecolor="white", linewidth=1.0))
for at in autotexts:
    at.set_fontsize(7)
ax2.legend(wedges, edu_counts.index, loc="lower center",
           bbox_to_anchor=(0.5, -0.28), ncol=2, fontsize=7, frameon=False)
ax2.set_title("(b) Education Level", loc="left", fontweight="bold")

# 1c Employment type
ax3 = fig.add_subplot(gs[1, 0])
emp_counts = df["employment_type_clean"].value_counts()
emp_colors  = [PAL["platform"], PAL["employed"]][:len(emp_counts)]
bars3 = ax3.barh(emp_counts.index, emp_counts.values,
                 color=emp_colors, edgecolor="white", linewidth=0.8, height=0.55)
ax3.set_xlabel("Frequency")
ax3.set_title("(c) Employment Type", loc="left", fontweight="bold")
for b in bars3:
    ax3.text(b.get_width() + 0.5, b.get_y() + b.get_height()/2,
             str(int(b.get_width())), va="center", fontsize=7)

# 1d Job type (full-time vs part-time)
ax4 = fig.add_subplot(gs[1, 1])
jt_counts = df["job_type"].value_counts()
jt_short = {v: v.split("(")[0].strip() for v in jt_counts.index}
jt_counts.index = [jt_short.get(i, i) for i in jt_counts.index]
colors_jt = [PAL["accent"], PAL["neutral"], PAL["warn"]][:len(jt_counts)]
bars4 = ax4.bar(range(len(jt_counts)), jt_counts.values,
                color=colors_jt, edgecolor="white", linewidth=0.8, width=0.6)
ax4.set_xticks(range(len(jt_counts)))
ax4.set_xticklabels(jt_counts.index, rotation=20, ha="right")
ax4.set_ylabel("Frequency")
ax4.set_title("(d) Job Category", loc="left", fontweight="bold")
for b in bars4:
    ax4.text(b.get_x() + b.get_width()/2, b.get_height() + 0.3,
             str(int(b.get_height())), ha="center", va="bottom", fontsize=7)

fig.suptitle("Figure 1. Socio-Demographic Profile of Gig Economy Riders, Karachi (N=212)",
             fontsize=11, fontweight="bold", y=1.01)
fig.savefig(os.path.join(FIGDIR, "fig01_demographics.png"),
            dpi=300, bbox_inches="tight")
plt.close()
print("  Saved: fig01_demographics.png")

# ─────────────────────────────────────────────────────────────────────────────
# FIG 2 — Working Conditions (hours, days, schedule autonomy)
# ─────────────────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(1, 3, figsize=(11, 4))
fig.subplots_adjust(wspace=0.38)

# 2a Daily hours histogram
ax = axes[0]
hours_data = df["daily_hours"].dropna()
ax.hist(hours_data, bins=15, color=PAL["platform"], edgecolor="white",
        linewidth=0.8, alpha=0.9)
ax.axvline(hours_data.mean(), color=PAL["warn"], linestyle="--",
           linewidth=1.4, label=f"Mean = {hours_data.mean():.1f}h")
ax.axvline(hours_data.median(), color=PAL["accent"], linestyle="-.",
           linewidth=1.4, label=f"Median = {hours_data.median():.1f}h")
ax.set_xlabel("Daily Hours Worked")
ax.set_ylabel("Frequency")
ax.set_title("(a) Daily Working Hours", loc="left", fontweight="bold")
ax.legend(frameon=False)

# 2b Days per week histogram
ax = axes[1]
days_data = df["days_per_week"].dropna()
day_counts = days_data.value_counts().sort_index()
ax.bar(day_counts.index, day_counts.values, color=PAL["employed"],
       edgecolor="white", linewidth=0.8, width=0.65)
ax.set_xlabel("Days per Week")
ax.set_ylabel("Frequency")
ax.set_title("(b) Days Worked per Week", loc="left", fontweight="bold")
ax.set_xticks(sorted(day_counts.index))

# 2c Schedule autonomy (by employment type)
ax = axes[2]
aut_order = [
    "No choice (fixed schedule)",
    "Very little choice",
    "Some choice",
    "A lot of choice (freedom over schedule)",
]
plat = df[df["employment_type_clean"] == "Platform Worker"]["schedule_autonomy"]
empl = df[df["employment_type_clean"] == "Formally Employed"]["schedule_autonomy"]

aut_short = {
    "No choice (fixed schedule)": "No choice",
    "Very little choice": "Little",
    "Some choice": "Some",
    "A lot of choice (freedom over schedule)": "A lot",
}

def pct_counts(series, order):
    c = series.value_counts(normalize=True) * 100
    return [c.get(k, 0) for k in order]

x     = np.arange(len(aut_order))
width = 0.38
ax.bar(x - width/2, pct_counts(plat, aut_order), width,
       label="Platform Worker", color=PAL["platform"], edgecolor="white")
ax.bar(x + width/2, pct_counts(empl, aut_order), width,
       label="Formally Employed", color=PAL["employed"], edgecolor="white")
ax.set_xticks(x)
ax.set_xticklabels([aut_short[k] for k in aut_order], rotation=20, ha="right")
ax.set_ylabel("Percentage (%)")
ax.set_title("(c) Schedule Autonomy by Employment", loc="left", fontweight="bold")
ax.legend(frameon=False)

fig.suptitle("Figure 2. Working Conditions of Gig Economy Riders",
             fontsize=11, fontweight="bold")
fig.savefig(os.path.join(FIGDIR, "fig02_working_conditions.png"),
            dpi=300, bbox_inches="tight")
plt.close()
print("  Saved: fig02_working_conditions.png")

# ─────────────────────────────────────────────────────────────────────────────
# FIG 3 — Income & Financial Security (2×2)
# ─────────────────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(10, 7))
fig.subplots_adjust(hspace=0.42, wspace=0.35)

# 3a Income distribution by employment type
ax = axes[0, 0]
plat_inc = df[df["employment_type_clean"]=="Platform Worker"]["monthly_income"].dropna()
empl_inc = df[df["employment_type_clean"]=="Formally Employed"]["monthly_income"].dropna()
ax.hist(plat_inc, bins=20, alpha=0.75, color=PAL["platform"],
        edgecolor="white", label="Platform Worker")
ax.hist(empl_inc, bins=20, alpha=0.75, color=PAL["employed"],
        edgecolor="white", label="Formally Employed")
ax.set_xlabel("Monthly Income (PKR)")
ax.set_ylabel("Frequency")
ax.set_title("(a) Income Distribution by Employment Type", loc="left", fontweight="bold")
ax.legend(frameon=False)

# 3b Net income boxplot
ax = axes[0, 1]
groups = [
    df[df["employment_type_clean"]=="Platform Worker"]["net_income"].dropna(),
    df[df["employment_type_clean"]=="Formally Employed"]["net_income"].dropna(),
]
bp = ax.boxplot(groups, patch_artist=True, notch=False,
                medianprops=dict(color="black", linewidth=2),
                whiskerprops=dict(linewidth=1.2),
                capprops=dict(linewidth=1.2),
                flierprops=dict(marker="o", markersize=3, alpha=0.5))
bp["boxes"][0].set_facecolor(PAL["light_blue"])
if len(bp["boxes"]) > 1:
    bp["boxes"][1].set_facecolor(PAL["light_ora"])
ax.axhline(0, color=PAL["warn"], linestyle="--", linewidth=1.2, alpha=0.8)
ax.set_xticks([1, 2])
ax.set_xticklabels(["Platform Worker", "Formally Employed"], rotation=15, ha="right")
ax.set_ylabel("Net Income (PKR)")
ax.set_title("(b) Net Income (Income − Expenditure)", loc="left", fontweight="bold")

# 3c Income sufficiency
ax = axes[1, 0]
suf = df.groupby("employment_type_clean")["income_sufficient"].value_counts(normalize=True).unstack().fillna(0) * 100
suf_cats = [c for c in ["Yes", "Partially", "No"] if c in suf.columns]
suf = suf[suf_cats]
x   = np.arange(len(suf.index))
cat_colors = [PAL["accent"], PAL["neutral"], PAL["warn"]]
bottom = np.zeros(len(suf))
for i, cat in enumerate(suf_cats):
    ax.bar(x, suf[cat].values, bottom=bottom, label=cat,
           color=cat_colors[i], edgecolor="white", linewidth=0.8, width=0.5)
    bottom += suf[cat].values
ax.set_xticks(x)
ax.set_xticklabels(suf.index, rotation=15, ha="right")
ax.set_ylabel("Percentage (%)")
ax.set_ylim(0, 110)
ax.set_title("(c) Income Sufficiency by Employment Type", loc="left", fontweight="bold")
ax.legend(frameon=False, ncol=3, loc="upper right")

# 3d Savings frequency
ax = axes[1, 1]
sav_order = [
    "Never (no savings at all)", "Rarely (once or twice a year)",
    "Sometimes (a few months a year)", "Often (most months)",
    "Always (every month)",
]
sav_short = {
    "Never (no savings at all)": "Never",
    "Rarely (once or twice a year)": "Rarely",
    "Sometimes (a few months a year)": "Sometimes",
    "Often (most months)": "Often",
    "Always (every month)": "Always",
}
sav_counts = df["savings_frequency"].value_counts()
sav_counts = sav_counts.reindex([s for s in sav_order if s in sav_counts.index])
sav_counts.index = [sav_short.get(i, i) for i in sav_counts.index]
colors_sav = plt.cm.RdYlGn(np.linspace(0.15, 0.85, len(sav_counts)))
ax.bar(range(len(sav_counts)), sav_counts.values, color=colors_sav,
       edgecolor="white", linewidth=0.8, width=0.6)
ax.set_xticks(range(len(sav_counts)))
ax.set_xticklabels(sav_counts.index, rotation=20, ha="right")
ax.set_ylabel("Frequency")
ax.set_title("(d) Savings Frequency", loc="left", fontweight="bold")

fig.suptitle("Figure 3. Financial Security and Income Patterns of Gig Economy Riders",
             fontsize=11, fontweight="bold")
fig.savefig(os.path.join(FIGDIR, "fig03_income_finance.png"),
            dpi=300, bbox_inches="tight")
plt.close()
print("  Saved: fig03_income_finance.png")

# ─────────────────────────────────────────────────────────────────────────────
# FIG 4 — Health & Well-being
# ─────────────────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(1, 3, figsize=(12, 4.5))
fig.subplots_adjust(wspace=0.40)

# 4a Health burden prevalence (horizontal bar)
ax = axes[0]
health_map = {
    "health_back": "Back pain", "health_shoulder": "Shoulder/Arm pain",
    "health_neck": "Neck pain", "health_knee": "Knee/Leg pain",
    "health_breathing": "Breathing issues", "health_throat": "Throat irritation",
}
prev = {lab: df[col].fillna(0).mean()*100
        for col, lab in health_map.items() if col in df.columns}
prev = dict(sorted(prev.items(), key=lambda x: x[1]))
ax.barh(list(prev.keys()), list(prev.values()),
        color=PAL["warn"], alpha=0.85, edgecolor="white", linewidth=0.8, height=0.6)
ax.set_xlabel("Prevalence (%)")
ax.set_title("(a) Health Problem Prevalence", loc="left", fontweight="bold")
for i, (lab, val) in enumerate(prev.items()):
    ax.text(val + 0.5, i, f"{val:.1f}%", va="center", fontsize=7)

# 4b Exhaustion / Stress / Burnout stacked bar
ax = axes[1]
well_cols  = ["physical_exhaustion", "mental_stress", "burnout"]
well_labels = ["Physical\nExhaustion", "Mental\nStress", "Burnout"]
well_order  = ["Never", "Rarely", "Sometimes", "Often", "Always"]
well_colors = ["#2ecc71", "#a8d8a8", "#f5cba7", "#f0a500", "#C0392B"]

data_matrix = []
for col in well_cols:
    if col in df.columns:
        counts = df[col].value_counts(normalize=True)*100
        data_matrix.append([counts.get(k, 0) for k in well_order])

data_matrix = np.array(data_matrix)
x = np.arange(len(well_labels))
bottom = np.zeros(len(well_labels))
for j, cat in enumerate(well_order):
    vals = data_matrix[:, j] if data_matrix.shape[1] > j else np.zeros(len(well_labels))
    ax.bar(x, vals, bottom=bottom, label=cat,
           color=well_colors[j], edgecolor="white", linewidth=0.6, width=0.55)
    bottom += vals

ax.set_xticks(x)
ax.set_xticklabels(well_labels)
ax.set_ylabel("Percentage (%)")
ax.set_ylim(0, 110)
ax.set_title("(b) Frequency of Exhaustion, Stress & Burnout", loc="left", fontweight="bold")
ax.legend(well_order, frameon=False, ncol=2, fontsize=7,
          loc="upper right", bbox_to_anchor=(1.0, 1.0))

# 4c Wellbeing stress index by employment type
ax = axes[2]
if "wellbeing_stress_index" in df.columns:
    plat_wbi = df[df["employment_type_clean"]=="Platform Worker"]["wellbeing_stress_index"].dropna()
    empl_wbi = df[df["employment_type_clean"]=="Formally Employed"]["wellbeing_stress_index"].dropna()
    bp = ax.boxplot([plat_wbi, empl_wbi], patch_artist=True, notch=False,
                    medianprops=dict(color="black", linewidth=2),
                    whiskerprops=dict(linewidth=1.2),
                    flierprops=dict(marker="o", markersize=3, alpha=0.5))
    bp["boxes"][0].set_facecolor(PAL["light_blue"])
    if len(bp["boxes"]) > 1:
        bp["boxes"][1].set_facecolor(PAL["light_ora"])
    ax.set_xticks([1, 2])
    ax.set_xticklabels(["Platform\nWorker", "Formally\nEmployed"])
    ax.set_ylabel("Wellbeing Stress Index (0–1)")
    ax.set_title("(c) Stress Index by Employment Type", loc="left", fontweight="bold")
    # Mann-Whitney U test
    u_stat, p_val = stats.mannwhitneyu(plat_wbi, empl_wbi, alternative="two-sided")
    ax.text(0.97, 0.97, f"p = {p_val:.3f}", transform=ax.transAxes,
            ha="right", va="top", fontsize=8,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="gray", alpha=0.8))

fig.suptitle("Figure 4. Occupational Health and Psychosocial Well-being of Gig Economy Riders",
             fontsize=11, fontweight="bold")
fig.savefig(os.path.join(FIGDIR, "fig04_health_wellbeing.png"),
            dpi=300, bbox_inches="tight")
plt.close()
print("  Saved: fig04_health_wellbeing.png")

# ─────────────────────────────────────────────────────────────────────────────
# FIG 5 — Job Benefits Comparison (Platform vs Employed)
# ─────────────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 4.5))
ben_map = {
    "benefit_health_ins":   "Health Insurance",
    "benefit_accident_ins": "Accident Insurance",
    "benefit_paid_leave":   "Paid Leave",
    "benefit_overtime":     "Overtime / Bonus",
    "benefit_pension":      "Pension",
}
ben_cats = [v for k, v in ben_map.items() if k in df.columns]
plat_ben = [df[df["employment_type_clean"]=="Platform Worker"][k].fillna(0).mean()*100
            for k in ben_map if k in df.columns]
empl_ben = [df[df["employment_type_clean"]=="Formally Employed"][k].fillna(0).mean()*100
            for k in ben_map if k in df.columns]

x     = np.arange(len(ben_cats))
width = 0.38
b1 = ax.bar(x - width/2, plat_ben, width, label="Platform Worker",
            color=PAL["platform"], edgecolor="white", linewidth=0.8)
b2 = ax.bar(x + width/2, empl_ben, width, label="Formally Employed",
            color=PAL["employed"], edgecolor="white", linewidth=0.8)
ax.set_xticks(x)
ax.set_xticklabels(ben_cats, rotation=20, ha="right")
ax.set_ylabel("Prevalence (%)")
ax.set_ylim(0, max(max(plat_ben), max(empl_ben)) * 1.20 + 5)
ax.set_title("Figure 5. Job Benefits Received by Employment Type",
             fontsize=11, fontweight="bold", loc="left")
ax.legend(frameon=False)
for b in list(b1) + list(b2):
    ax.text(b.get_x() + b.get_width()/2, b.get_height() + 0.5,
            f"{b.get_height():.0f}%", ha="center", va="bottom", fontsize=7)

fig.savefig(os.path.join(FIGDIR, "fig05_benefits.png"),
            dpi=300, bbox_inches="tight")
plt.close()
print("  Saved: fig05_benefits.png")

# ─────────────────────────────────────────────────────────────────────────────
# INFERENTIAL STATISTICS — Chi-Square & Mann-Whitney U
# ─────────────────────────────────────────────────────────────────────────────
def chi_square(col, group_col="employment_type_clean"):
    sub = df[[group_col, col]].dropna()
    ct  = pd.crosstab(sub[group_col], sub[col])
    chi2, p, dof, _ = stats.chi2_contingency(ct)
    return {"chi2": round(chi2, 3), "p": round(p, 4), "dof": int(dof), "n": int(len(sub))}

def mann_whitney(col, group_col="employment_type_clean"):
    g1 = df[df[group_col]=="Platform Worker"][col].dropna()
    g2 = df[df[group_col]=="Formally Employed"][col].dropna()
    if len(g1) < 2 or len(g2) < 2:
        return None
    u, p = stats.mannwhitneyu(g1, g2, alternative="two-sided")
    return {"U": round(u, 2), "p": round(p, 4),
            "median_platform": round(g1.median(), 2),
            "median_employed": round(g2.median(), 2),
            "n_platform": int(len(g1)), "n_employed": int(len(g2))}

chi_tests = {}
for col in ["income_sufficient", "decent_livelihood", "intend_to_stay",
            "prefers_fixed_job", "would_recommend", "would_leave_for_better"]:
    if col in df.columns:
        chi_tests[col] = chi_square(col)

mw_tests = {}
for col in ["monthly_income", "monthly_expenditure", "net_income",
            "daily_hours", "days_per_week", "weekly_hours",
            "physical_exhaustion_score", "mental_stress_score",
            "burnout_score", "job_satisfaction_score", "job_security_rating_score",
            "health_burden_score", "benefits_count", "wellbeing_stress_index"]:
    if col in df.columns:
        r = mann_whitney(col)
        if r:
            mw_tests[col] = r

results["chi_square_tests"] = chi_tests
results["mann_whitney_tests"] = mw_tests

# Basic descriptives
desc = df.describe(include="all").loc[
    ["count","mean","std","min","25%","50%","75%","max"]
].to_dict()
results["descriptive_stats"] = {k: {m: (float(v) if pd.notna(v) else None)
                                     for m, v in mv.items()}
                                 for k, mv in desc.items()}

with open(os.path.join(OUTDIR, "stats_results.json"), "w") as f:
    json.dump(results, f, indent=2, default=str)

print("\nPHASE 2 COMPLETE")
print(f"  Figures saved to: {FIGDIR}")
print(f"  Stats saved to:   {OUTDIR}/stats_results.json")
