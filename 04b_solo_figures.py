"""
Phase 2B — Solo Figures (Part B: Health, Wellbeing, Job Perceptions, Cross-tabs)
"""
import pandas as pd, numpy as np, os, warnings
from scipy.stats import mannwhitneyu, chi2_contingency, spearmanr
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
PAL_P, PAL_E, PAL_A, PAL_W = "#2C6FBF", "#E8732A", "#1A9E72", "#C0392B"

df = pd.read_csv(r"e:\SurveyNo2\outputs\data_cleaned.csv")
FIGDIR = r"e:\SurveyNo2\figures\solo"
os.makedirs(FIGDIR, exist_ok=True)
N = len(df)

def find_col(keyword):
    """Find column by keyword substring match."""
    matches = [c for c in df.columns if keyword.lower() in c.lower()]
    return matches[0] if matches else None

def savefig(fig, name):
    fig.savefig(os.path.join(FIGDIR, name), dpi=300, bbox_inches="tight")
    plt.close(); print(f"  {name}")

# ── S13: Health Problem Prevalence ────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 4))
hmap = {"health_back":"Back Pain","health_shoulder":"Shoulder/Arm Pain",
        "health_neck":"Neck Pain","health_knee":"Knee/Leg Pain",
        "health_breathing":"Breathing Issues","health_throat":"Throat Irritation"}
prev = {v: df[k].fillna(0).mean()*100 for k,v in hmap.items() if k in df.columns}
prev = dict(sorted(prev.items(), key=lambda x: x[1]))
ax.barh(list(prev.keys()), list(prev.values()), color=PAL_W, alpha=0.85,
        edgecolor="white", height=0.55)
ax.set_xlabel("Prevalence (%)")
ax.set_title("Health Problem Prevalence Among Riders", fontweight="bold", loc="left")
for i,(lab,val) in enumerate(prev.items()):
    ax.text(val+0.5, i, f"{val:.1f}%", va="center", fontsize=8)
savefig(fig, "S13_health_prevalence.png")

# ── S14: Physical Exhaustion Frequency ────────────────────────────────────
fig, ax = plt.subplots(figsize=(6, 4))
order = ["Never","Rarely","Sometimes","Often","Always"]
colors5 = ["#2ecc71","#a8d8a8","#f5cba7","#f0a500","#C0392B"]
pe = df["physical_exhaustion"].value_counts().reindex([o for o in order if o in df["physical_exhaustion"].values])
ax.bar(range(len(pe)), pe.values, color=colors5[:len(pe)], edgecolor="white", width=0.6)
ax.set_xticks(range(len(pe))); ax.set_xticklabels(pe.index)
ax.set_ylabel("Frequency")
ax.set_title("How Often Do Riders Feel Physically Exhausted?", fontweight="bold", loc="left")
for i,v in enumerate(pe.values):
    ax.text(i, v+0.3, f"{v}", ha="center", fontsize=8)
savefig(fig, "S14_physical_exhaustion.png")

# ── S15: Mental Stress Frequency ──────────────────────────────────────────
fig, ax = plt.subplots(figsize=(6, 4))
ms = df["mental_stress"].value_counts().reindex([o for o in order if o in df["mental_stress"].values])
ax.bar(range(len(ms)), ms.values, color=colors5[:len(ms)], edgecolor="white", width=0.6)
ax.set_xticks(range(len(ms))); ax.set_xticklabels(ms.index)
ax.set_ylabel("Frequency")
ax.set_title("How Often Do Riders Feel Mentally Stressed?", fontweight="bold", loc="left")
for i,v in enumerate(ms.values):
    ax.text(i, v+0.3, f"{v}", ha="center", fontsize=8)
savefig(fig, "S15_mental_stress.png")

# ── S16: Burnout Frequency ───────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(6, 4))
bo = df["burnout"].value_counts().reindex([o for o in order if o in df["burnout"].values])
ax.bar(range(len(bo)), bo.values, color=colors5[:len(bo)], edgecolor="white", width=0.6)
ax.set_xticks(range(len(bo))); ax.set_xticklabels(bo.index)
ax.set_ylabel("Frequency")
ax.set_title("How Often Do Riders Feel Burned Out?", fontweight="bold", loc="left")
for i,v in enumerate(bo.values):
    ax.text(i, v+0.3, f"{v}", ha="center", fontsize=8)
savefig(fig, "S16_burnout.png")

# ── S17: Wellbeing Stress Index Distribution ──────────────────────────────
fig, ax = plt.subplots(figsize=(6, 4))
wbi = df["wellbeing_stress_index"].dropna()
ax.hist(wbi, bins=15, color=PAL_P, edgecolor="white", alpha=0.9)
ax.axvline(wbi.mean(), color=PAL_W, ls="--", lw=1.5, label=f"Mean={wbi.mean():.2f}")
ax.set_xlabel("Wellbeing Stress Index (0=low, 1=high stress)")
ax.set_ylabel("Frequency")
ax.set_title("Distribution of Composite Wellbeing Stress Index", fontweight="bold", loc="left")
ax.legend(frameon=False)
savefig(fig, "S17_wellbeing_index.png")

# ── S18: Job Satisfaction ─────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(6, 4))
sat_order = ["Very dissatisfied","Dissatisfied","Neutral","Satisfied","Very satisfied"]
sat_colors = ["#C0392B","#f0a500","#f5cba7","#a8d8a8","#2ecc71"]
js = df["job_satisfaction"].value_counts().reindex([o for o in sat_order if o in df["job_satisfaction"].values])
ax.bar(range(len(js)), js.values, color=sat_colors[:len(js)], edgecolor="white", width=0.6)
ax.set_xticks(range(len(js))); ax.set_xticklabels(js.index, rotation=20, ha="right")
ax.set_ylabel("Frequency")
ax.set_title("Overall Job Satisfaction", fontweight="bold", loc="left")
for i,v in enumerate(js.values):
    ax.text(i, v+0.3, f"{v}", ha="center", fontsize=8)
savefig(fig, "S18_job_satisfaction.png")

# ── S19: Job Security Rating ─────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(6, 4))
sec_order = ["Very low","Low","Medium","High","Very high"]
jsr = df["job_security_rating"].value_counts().reindex([o for o in sec_order if o in df["job_security_rating"].values])
ax.bar(range(len(jsr)), jsr.values, color=plt.cm.RdYlGn(np.linspace(0.15,0.85,len(jsr))),
       edgecolor="white", width=0.6)
ax.set_xticks(range(len(jsr))); ax.set_xticklabels(jsr.index)
ax.set_ylabel("Frequency")
ax.set_title("Perceived Job Security", fontweight="bold", loc="left")
savefig(fig, "S19_job_security.png")

# ── S20: Preferred Fixed Job ──────────────────────────────────────────────
pf_col = find_col("prefer") or find_col("fixed")
if pf_col:
    fig, ax = plt.subplots(figsize=(5, 3.5))
    pf = df[pf_col].value_counts()
    ax.bar(range(len(pf)), pf.values, color=[PAL_P,PAL_E,PAL_A][:len(pf)],
           edgecolor="white", width=0.5)
    ax.set_xticks(range(len(pf))); ax.set_xticklabels(pf.index)
    ax.set_ylabel("Frequency")
    ax.set_title("Would You Prefer a Fixed 9-5 Job?", fontweight="bold", loc="left")
    for i,v in enumerate(pf.values):
        ax.text(i, v+0.3, f"{v} ({v/N*100:.1f}%)", ha="center", fontsize=8)
    savefig(fig, "S20_prefers_fixed_job.png")
else:
    print("  SKIP S20: column not found")

# ── S21: Main Reason for Choosing Job ─────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 5))
mr = df["main_reason"].value_counts().head(8)
mr_short = [r[:35]+"..." if len(str(r))>35 else str(r) for r in mr.index]
ax.barh(range(len(mr)), mr.values, color=plt.cm.Blues(np.linspace(0.35,0.85,len(mr))),
        edgecolor="white", height=0.6)
ax.set_yticks(range(len(mr))); ax.set_yticklabels(mr_short, fontsize=7)
ax.set_xlabel("Frequency")
ax.set_title("Main Reason for Choosing This Job", fontweight="bold", loc="left")
for i,v in enumerate(mr.values):
    ax.text(v+0.3, i, f"{v}", va="center", fontsize=8)
savefig(fig, "S21_main_reason.png")

# ── S22: Tenure ───────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(6, 4))
ten = df["tenure"].value_counts()
ax.bar(range(len(ten)), ten.values, color=plt.cm.Oranges(np.linspace(0.3,0.8,len(ten))),
       edgecolor="white", width=0.6)
ax.set_xticks(range(len(ten))); ax.set_xticklabels(ten.index, rotation=25, ha="right")
ax.set_ylabel("Frequency")
ax.set_title("How Long Have You Been Working as a Rider?", fontweight="bold", loc="left")
savefig(fig, "S22_tenure.png")

# ── S23: Incidents Experienced ────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(5, 3.5))
inc = df["had_incidents"].value_counts()
ax.bar(range(len(inc)), inc.values, color=[PAL_W,PAL_A][:len(inc)],
       edgecolor="white", width=0.4)
ax.set_xticks(range(len(inc))); ax.set_xticklabels(inc.index)
ax.set_ylabel("Frequency")
ax.set_title("Have You Experienced Incidents While Working?", fontweight="bold", loc="left")
for i,v in enumerate(inc.values):
    ax.text(i, v+0.3, f"{v} ({v/N*100:.1f}%)", ha="center", fontsize=8)
savefig(fig, "S23_incidents.png")

# ── S24: Desired Improvement ─────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 5))
di = df["desired_improvement"].value_counts().head(8)
di_short = [r[:40]+"..." if len(str(r))>40 else str(r) for r in di.index]
ax.barh(range(len(di)), di.values, color=plt.cm.Greens(np.linspace(0.35,0.85,len(di))),
        edgecolor="white", height=0.6)
ax.set_yticks(range(len(di))); ax.set_yticklabels(di_short, fontsize=7)
ax.set_xlabel("Frequency")
ax.set_title("Most Desired Workplace Improvement", fontweight="bold", loc="left")
savefig(fig, "S24_desired_improvement.png")

# ── S25: Correlation Heatmap (key numeric vars) ──────────────────────────
fig, ax = plt.subplots(figsize=(8, 7))
corr_cols = ["daily_hours","days_per_week","weekly_hours","monthly_income",
             "net_income","health_burden_score","benefits_count",
             "physical_exhaustion_score","mental_stress_score","burnout_score",
             "job_satisfaction_score","job_security_rating_score","wellbeing_stress_index"]
corr_cols = [c for c in corr_cols if c in df.columns]
corr_df = df[corr_cols].corr(method="spearman")
short_names = [c.replace("_score","").replace("_"," ").title()[:18] for c in corr_cols]
im = ax.imshow(corr_df.values, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
ax.set_xticks(range(len(corr_cols))); ax.set_yticks(range(len(corr_cols)))
ax.set_xticklabels(short_names, rotation=45, ha="right", fontsize=7)
ax.set_yticklabels(short_names, fontsize=7)
for i in range(len(corr_cols)):
    for j in range(len(corr_cols)):
        ax.text(j, i, f"{corr_df.values[i,j]:.2f}", ha="center", va="center", fontsize=6,
                color="white" if abs(corr_df.values[i,j])>0.5 else "black")
plt.colorbar(im, ax=ax, shrink=0.8, label="Spearman rho")
ax.set_title("Spearman Correlation Matrix — Key Numeric Variables", fontweight="bold", loc="left")
savefig(fig, "S25_correlation_heatmap.png")

# ── S26: Scatter — Income vs Satisfaction ─────────────────────────────────
fig, ax = plt.subplots(figsize=(6, 4.5))
sub = df[["monthly_income","job_satisfaction_score","employment_type_clean"]].dropna()
for grp, color, mk in [("Platform Worker",PAL_P,"o"),("Formally Employed",PAL_E,"s")]:
    g = sub[sub["employment_type_clean"]==grp]
    ax.scatter(g["monthly_income"], g["job_satisfaction_score"]+np.random.uniform(-0.15,0.15,len(g)),
               c=color, marker=mk, alpha=0.6, s=25, label=grp, edgecolors="white", linewidth=0.5)
rho, pval = spearmanr(sub["monthly_income"], sub["job_satisfaction_score"])
ax.set_xlabel("Monthly Income (PKR)"); ax.set_ylabel("Job Satisfaction Score (1-5)")
ax.set_title("Income vs Job Satisfaction", fontweight="bold", loc="left")
ax.text(0.03,0.97,f"Spearman rho={rho:.3f}, p={pval:.4f}",transform=ax.transAxes,
        fontsize=8,va="top",bbox=dict(boxstyle="round,pad=0.3",fc="white",ec="gray",alpha=0.8))
ax.legend(frameon=False)
savefig(fig, "S26_income_vs_satisfaction.png")

print(f"\nPart B done: 14 more solo figures saved to {FIGDIR}")
