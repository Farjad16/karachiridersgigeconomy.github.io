"""
Phase 2B — Solo Figures (Part A: Demographics & Working Conditions)
One variable per figure, publication-quality, academic formatting.
"""
import pandas as pd, numpy as np, os, warnings
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
warnings.filterwarnings("ignore")

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9,
    "axes.titlesize": 11, "axes.labelsize": 10,
    "xtick.labelsize": 8, "ytick.labelsize": 8,
    "legend.fontsize": 8, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True,
    "grid.alpha": 0.25, "grid.linestyle": "--", "figure.dpi": 150,
})
PAL_P, PAL_E = "#2C6FBF", "#E8732A"

df = pd.read_csv(r"e:\SurveyNo2\outputs\data_cleaned.csv")
FIGDIR = r"e:\SurveyNo2\figures\solo"
os.makedirs(FIGDIR, exist_ok=True)
N = len(df)

def savefig(fig, name):
    fig.savefig(os.path.join(FIGDIR, name), dpi=300, bbox_inches="tight")
    plt.close(); print(f"  {name}")

# ── S01: Age Distribution ─────────────────────────────────────────────────
age_order = ["18-25 years","26-30 years","31-40 years","41-50 years","51+ years"]
# try unicode dash too
for col_val in df["age_group"].dropna().unique():
    for ao in list(age_order):
        if ao.replace("-","")==col_val.replace("\u2013","").replace("-",""):
            age_order[age_order.index(ao)] = col_val
ac = df["age_group"].value_counts().reindex([a for a in age_order if a in df["age_group"].values])
fig, ax = plt.subplots(figsize=(6, 4))
bars = ax.bar(range(len(ac)), ac.values, color=PAL_P, edgecolor="white", width=0.6)
ax.set_xticks(range(len(ac))); ax.set_xticklabels(ac.index, rotation=25, ha="right")
ax.set_ylabel("Frequency"); ax.set_xlabel("Age Group")
ax.set_title(f"Age Distribution of Gig Economy Riders (N={N})", fontweight="bold", loc="left")
for b in bars:
    ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.4, str(int(b.get_height())),
            ha="center", va="bottom", fontsize=8)
savefig(fig, "S01_age_distribution.png")

# ── S02: Education Level ──────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(6, 4))
ec = df["education"].value_counts()
short = {"Primary school or less":"Primary","Middle school completed":"Middle",
         "Secondary (high) school completed":"Secondary",
         "Intermediate (college) completed":"Intermediate",
         "Bachelor's degree or higher":"Bachelor+"}
ec.index = [short.get(i,i) for i in ec.index]
colors = plt.cm.Blues(np.linspace(0.35,0.85,len(ec)))
ax.barh(range(len(ec)), ec.values, color=colors, edgecolor="white", height=0.6)
ax.set_yticks(range(len(ec))); ax.set_yticklabels(ec.index)
ax.set_xlabel("Frequency")
ax.set_title(f"Education Level of Riders (N={N})", fontweight="bold", loc="left")
for i,v in enumerate(ec.values):
    ax.text(v+0.3, i, f"{v} ({v/N*100:.1f}%)", va="center", fontsize=7)
savefig(fig, "S02_education.png")

# ── S03: Employment Type (Platform vs Employed) ──────────────────────────
fig, ax = plt.subplots(figsize=(5, 3.5))
etc = df["employment_type_clean"].value_counts()
ax.bar(range(len(etc)), etc.values, color=[PAL_P, PAL_E][:len(etc)],
       edgecolor="white", width=0.5)
ax.set_xticks(range(len(etc))); ax.set_xticklabels(etc.index)
ax.set_ylabel("Frequency")
ax.set_title("Employment Type Distribution", fontweight="bold", loc="left")
for i,v in enumerate(etc.values):
    ax.text(i, v+0.5, f"{v} ({v/N*100:.1f}%)", ha="center", fontsize=8)
savefig(fig, "S03_employment_type.png")

# ── S04: Marital Status ──────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(5, 3.5))
mc = df["marital_status"].value_counts()
wedges, _, autotexts = ax.pie(mc.values, labels=mc.index, autopct="%1.1f%%",
    colors=["#2C6FBF","#E8732A","#1A9E72"][:len(mc)], startangle=90,
    wedgeprops=dict(edgecolor="white",linewidth=1.2))
for at in autotexts: at.set_fontsize(8)
ax.set_title("Marital Status", fontweight="bold")
savefig(fig, "S04_marital_status.png")

# ── S05: Daily Hours Histogram ────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(6, 4))
h = df["daily_hours"].dropna()
ax.hist(h, bins=15, color=PAL_P, edgecolor="white", alpha=0.9)
ax.axvline(h.mean(), color="#C0392B", ls="--", lw=1.5, label=f"Mean={h.mean():.1f}h")
ax.axvline(h.median(), color="#1A9E72", ls="-.", lw=1.5, label=f"Median={h.median():.1f}h")
ax.set_xlabel("Daily Working Hours"); ax.set_ylabel("Frequency")
ax.set_title("Distribution of Daily Working Hours", fontweight="bold", loc="left")
ax.legend(frameon=False)
savefig(fig, "S05_daily_hours.png")

# ── S06: Days per Week ────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(5, 3.5))
dc = df["days_per_week"].dropna().value_counts().sort_index()
ax.bar(dc.index, dc.values, color=PAL_E, edgecolor="white", width=0.6)
ax.set_xlabel("Days per Week"); ax.set_ylabel("Frequency")
ax.set_title("Working Days per Week", fontweight="bold", loc="left")
ax.set_xticks(sorted(dc.index))
savefig(fig, "S06_days_per_week.png")

# ── S07: Weekly Hours by Employment Type (boxplot) ────────────────────────
fig, ax = plt.subplots(figsize=(5, 4))
g1 = df[df["employment_type_clean"]=="Platform Worker"]["weekly_hours"].dropna()
g2 = df[df["employment_type_clean"]=="Formally Employed"]["weekly_hours"].dropna()
bp = ax.boxplot([g1,g2], patch_artist=True, notch=False,
    medianprops=dict(color="black",lw=2), whiskerprops=dict(lw=1.2),
    flierprops=dict(marker="o",ms=3,alpha=0.5))
bp["boxes"][0].set_facecolor("#A8C8F0")
if len(bp["boxes"])>1: bp["boxes"][1].set_facecolor("#F5C49A")
ax.set_xticklabels(["Platform Worker","Formally Employed"])
ax.set_ylabel("Weekly Hours")
ax.set_title("Weekly Working Hours by Employment Type", fontweight="bold", loc="left")
from scipy.stats import mannwhitneyu
u,p = mannwhitneyu(g1,g2,alternative="two-sided")
ax.text(0.97,0.97,f"Mann-Whitney U\np = {p:.4f}",transform=ax.transAxes,
        ha="right",va="top",fontsize=8,
        bbox=dict(boxstyle="round,pad=0.3",fc="white",ec="gray",alpha=0.8))
savefig(fig, "S07_weekly_hours_boxplot.png")

# ── S08: Schedule Autonomy ────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(6, 4))
sa = df["schedule_autonomy"].value_counts()
short_sa = {"No choice (fixed schedule)":"No choice","Very little choice":"Little",
            "Some choice":"Some","A lot of choice (freedom over schedule)":"A lot"}
sa.index = [short_sa.get(i,i) for i in sa.index]
ax.bar(range(len(sa)), sa.values, color=plt.cm.Greens(np.linspace(0.3,0.8,len(sa))),
       edgecolor="white", width=0.6)
ax.set_xticks(range(len(sa))); ax.set_xticklabels(sa.index, rotation=15, ha="right")
ax.set_ylabel("Frequency")
ax.set_title("Schedule Autonomy", fontweight="bold", loc="left")
savefig(fig, "S08_schedule_autonomy.png")

# ── S09: Monthly Income by Employment Type ────────────────────────────────
fig, ax = plt.subplots(figsize=(6, 4))
pi = df[df["employment_type_clean"]=="Platform Worker"]["monthly_income"].dropna()
ei = df[df["employment_type_clean"]=="Formally Employed"]["monthly_income"].dropna()
bp = ax.boxplot([pi,ei], patch_artist=True, notch=False,
    medianprops=dict(color="black",lw=2), whiskerprops=dict(lw=1.2),
    flierprops=dict(marker="o",ms=3,alpha=0.5))
bp["boxes"][0].set_facecolor("#A8C8F0")
if len(bp["boxes"])>1: bp["boxes"][1].set_facecolor("#F5C49A")
ax.set_xticklabels(["Platform Worker","Formally Employed"])
ax.set_ylabel("Monthly Income (PKR)")
ax.set_title("Monthly Income by Employment Type", fontweight="bold", loc="left")
u,p = mannwhitneyu(pi,ei,alternative="two-sided")
ax.text(0.97,0.97,f"Mann-Whitney U\np = {p:.4f}",transform=ax.transAxes,
        ha="right",va="top",fontsize=8,
        bbox=dict(boxstyle="round,pad=0.3",fc="white",ec="gray",alpha=0.8))
savefig(fig, "S09_income_boxplot.png")

# ── S10: Net Income Distribution ──────────────────────────────────────────
fig, ax = plt.subplots(figsize=(6, 4))
ni = df["net_income"].dropna()
ax.hist(ni, bins=20, color=PAL_P, edgecolor="white", alpha=0.9)
ax.axvline(0, color="#C0392B", ls="--", lw=1.5, label="Break-even (0)")
ax.axvline(ni.mean(), color="#1A9E72", ls="-.", lw=1.5, label=f"Mean={ni.mean():,.0f}")
ax.set_xlabel("Net Income (PKR)"); ax.set_ylabel("Frequency")
ax.set_title("Net Income Distribution (Income - Expenditure)", fontweight="bold", loc="left")
ax.legend(frameon=False)
pct_deficit = (ni < 0).mean() * 100
ax.text(0.03,0.95,f"{pct_deficit:.1f}% in deficit",transform=ax.transAxes,
        fontsize=8, color="#C0392B", fontweight="bold", va="top")
savefig(fig, "S10_net_income.png")

# ── S11: Income Sufficiency ──────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(5, 3.5))
isc = df["income_sufficient"].value_counts()
colors_is = {"Yes":"#1A9E72","Partially":"#F0A500","No":"#C0392B"}
ax.bar(range(len(isc)), isc.values,
       color=[colors_is.get(i,"#7A7A7A") for i in isc.index],
       edgecolor="white", width=0.5)
ax.set_xticks(range(len(isc))); ax.set_xticklabels(isc.index)
ax.set_ylabel("Frequency")
ax.set_title("Is Income Sufficient to Cover Expenses?", fontweight="bold", loc="left")
for i,v in enumerate(isc.values):
    ax.text(i, v+0.5, f"{v} ({v/N*100:.1f}%)", ha="center", fontsize=8)
savefig(fig, "S11_income_sufficiency.png")

# ── S12: Migration Status ────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(5, 3.5))
mg = df["migrant"].value_counts()
ax.bar(range(len(mg)), mg.values, color=[PAL_P,"#7A7A7A"][:len(mg)],
       edgecolor="white", width=0.4)
ax.set_xticks(range(len(mg))); ax.set_xticklabels(mg.index)
ax.set_ylabel("Frequency")
ax.set_title("Migration Status", fontweight="bold", loc="left")
for i,v in enumerate(mg.values):
    ax.text(i, v+0.5, f"{v} ({v/N*100:.1f}%)", ha="center", fontsize=8)
savefig(fig, "S12_migration.png")

print(f"\nPart A done: 12 solo figures saved to {FIGDIR}")
