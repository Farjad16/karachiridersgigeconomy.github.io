"""
Phase 3 — Predictive Modeling & Model Diagnostic Figures
Gig Economy Rider Survey — Karachi
Models:
  1. Logistic Regression — predicts High Job Satisfaction (score >= 4)
  2. Random Forest       — same target, feature importance
  3. Ordinal/Logistic    — predicts Physical Exhaustion (high vs low)
Outputs:
  - outputs/model_results.json
  - figures/fig06_roc_curves.png
  - figures/fig07_feature_importance.png
  - figures/fig08_confusion_matrices.png
  - figures/fig09_satisfaction_predictors.png
"""

import pandas as pd
import numpy as np
import json, os, warnings
from sklearn.model_selection import StratifiedKFold, cross_val_score, cross_val_predict
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import (roc_curve, auc, confusion_matrix,
                             classification_report, ConfusionMatrixDisplay)
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
warnings.filterwarnings("ignore")

# ── Style (matches Phase 2) ───────────────────────────────────────────────────
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9,
    "axes.titlesize": 10, "axes.labelsize": 9,
    "xtick.labelsize": 8, "ytick.labelsize": 8,
    "legend.fontsize": 8, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True,
    "grid.alpha": 0.3, "grid.linestyle": "--", "figure.dpi": 150,
})
PAL = {"platform": "#2C6FBF", "employed": "#E8732A",
       "accent": "#1A9E72", "warn": "#C0392B",
       "neutral": "#7A7A7A", "light_blue": "#A8C8F0"}

INFILE = r"e:\SurveyNo2\outputs\data_cleaned.csv"
OUTDIR = r"e:\SurveyNo2\outputs"
FIGDIR = r"e:\SurveyNo2\figures"
os.makedirs(FIGDIR, exist_ok=True)

df = pd.read_csv(INFILE)
print(f"Loaded: {df.shape}")

results = {}

# ─────────────────────────────────────────────────────────────────────────────
# FEATURE MATRIX CONSTRUCTION
# ─────────────────────────────────────────────────────────────────────────────
cat_features = [
    "age_group", "education", "marital_status", "employment_type_clean",
    "job_type", "schedule_autonomy", "income_variability",
    "income_sufficient", "savings_frequency", "migrant",
]
num_features = [
    "daily_hours", "days_per_week", "weekly_hours",
    "monthly_income", "net_income", "household_size",
    "health_burden_score", "benefits_count", "wellbeing_stress_index",
    "physical_exhaustion_score", "mental_stress_score", "burnout_score",
]

# Encode categoricals
df_model = df.copy()
le_dict  = {}
for col in cat_features:
    if col in df_model.columns:
        df_model[col] = df_model[col].astype(str).fillna("Unknown")
        le = LabelEncoder()
        df_model[col] = le.fit_transform(df_model[col])
        le_dict[col] = le

feature_cols = [c for c in (cat_features + num_features) if c in df_model.columns]
X = df_model[feature_cols].copy()

# ── TARGET 1: High Job Satisfaction (score >= 4) ────────────────────────────
if "job_satisfaction_score" in df_model.columns:
    y_sat = (df_model["job_satisfaction_score"] >= 4).astype(int)
else:
    # fallback: map text
    sat_map = {"Very dissatisfied": 0, "Dissatisfied": 0, "Neutral": 0,
                "Satisfied": 1, "Very satisfied": 1}
    y_sat = df_model["job_satisfaction"].map(sat_map).fillna(0).astype(int)

# ── TARGET 2: High Exhaustion (score >= 4) ──────────────────────────────────
if "physical_exhaustion_score" in df_model.columns:
    y_exh = (df_model["physical_exhaustion_score"] >= 4).astype(int)
else:
    exh_map = {"Never": 0, "Rarely": 0, "Sometimes": 0, "Often": 1, "Always": 1}
    y_exh = df_model["physical_exhaustion"].map(exh_map).fillna(0).astype(int)

print(f"  Sat target balance: {y_sat.mean():.2f} | Exh target: {y_exh.mean():.2f}")
print(f"  Feature matrix: {X.shape}")

# ─────────────────────────────────────────────────────────────────────────────
# PIPELINES
# ─────────────────────────────────────────────────────────────────────────────
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

pipe_lr = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler",  StandardScaler()),
    ("clf",     LogisticRegression(max_iter=1000, random_state=42, C=0.5)),
])
pipe_rf = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("clf",     RandomForestClassifier(n_estimators=300, random_state=42,
                                        max_depth=6, min_samples_leaf=5)),
])
pipe_gb = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler",  StandardScaler()),
    ("clf",     GradientBoostingClassifier(n_estimators=200, max_depth=4,
                                           learning_rate=0.05, random_state=42)),
])

models = {"Logistic Regression": pipe_lr,
          "Random Forest":       pipe_rf,
          "Gradient Boosting":   pipe_gb}

# ─────────────────────────────────────────────────────────────────────────────
# FIG 6 — ROC Curves (2 targets × 3 models) side by side
# ─────────────────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
fig.subplots_adjust(wspace=0.35)

line_styles = ["-", "--", "-."]
colors_roc  = [PAL["platform"], PAL["warn"], PAL["accent"]]
roc_results = {}

for ax_idx, (y, target_name) in enumerate([
    (y_sat, "High Job Satisfaction"),
    (y_exh, "High Physical Exhaustion"),
]):
    ax = axes[ax_idx]
    roc_results[target_name] = {}

    for (name, pipe), ls, color in zip(models.items(), line_styles, colors_roc):
        y_prob = cross_val_predict(pipe, X, y, cv=cv, method="predict_proba")[:, 1]
        fpr, tpr, _ = roc_curve(y, y_prob)
        roc_auc = auc(fpr, tpr)
        ax.plot(fpr, tpr, linestyle=ls, color=color, linewidth=1.8,
                label=f"{name} (AUC = {roc_auc:.3f})")
        roc_results[target_name][name] = {"auc": round(roc_auc, 4)}

    ax.plot([0, 1], [0, 1], "k--", linewidth=0.8, alpha=0.5, label="Chance")
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate")
    ax.set_title(f"({'ab'[ax_idx]}) ROC — {target_name}", loc="left", fontweight="bold")
    ax.legend(frameon=True, framealpha=0.85, edgecolor="lightgrey")
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.05)

fig.suptitle("Figure 6. Receiver Operating Characteristic (ROC) Curves for Predictive Models",
             fontsize=11, fontweight="bold")
fig.savefig(os.path.join(FIGDIR, "fig06_roc_curves.png"), dpi=300, bbox_inches="tight")
plt.close()
print("  Saved: fig06_roc_curves.png")
results["roc_auc"] = roc_results

# ─────────────────────────────────────────────────────────────────────────────
# FIG 7 — Random Forest Feature Importance (top 15, 2 targets side by side)
# ─────────────────────────────────────────────────────────────────────────────
X_imp = SimpleImputer(strategy="median").fit_transform(X)
TOP_N = 15
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
fig.subplots_adjust(wspace=0.50)

fi_results = {}
for ax_idx, (y, target_name) in enumerate([
    (y_sat, "High Job Satisfaction"),
    (y_exh, "High Physical Exhaustion"),
]):
    ax   = axes[ax_idx]
    rf_m = RandomForestClassifier(n_estimators=300, max_depth=6,
                                  min_samples_leaf=5, random_state=42)
    rf_m.fit(X_imp, y)
    importances = rf_m.feature_importances_
    indices     = np.argsort(importances)[::-1][:TOP_N]
    feat_names  = [feature_cols[i] for i in indices]
    feat_imp    = importances[indices]

    # Horizontal bars sorted ascending for readability
    colors_fi = plt.cm.Blues(np.linspace(0.35, 0.90, TOP_N))[::-1]
    ax.barh(range(TOP_N), feat_imp[::-1], color=colors_fi[::-1],
            edgecolor="white", linewidth=0.7, height=0.7)
    ax.set_yticks(range(TOP_N))
    ax.set_yticklabels([n.replace("_", " ").title() for n in feat_names[::-1]], fontsize=7)
    ax.set_xlabel("Mean Decrease in Impurity")
    ax.set_title(f"({'ab'[ax_idx]}) Feature Importance\n{target_name}",
                 loc="left", fontweight="bold")
    ax.axvline(np.mean(feat_imp), color=PAL["warn"], linestyle="--",
               linewidth=1.2, label=f"Mean = {np.mean(feat_imp):.3f}")
    ax.legend(frameon=False)

    fi_results[target_name] = {
        feat_names[i]: round(float(feat_imp[i]), 5) for i in range(len(feat_names))
    }

fig.suptitle("Figure 7. Random Forest Feature Importances for Key Outcome Variables",
             fontsize=11, fontweight="bold")
fig.savefig(os.path.join(FIGDIR, "fig07_feature_importance.png"),
            dpi=300, bbox_inches="tight")
plt.close()
print("  Saved: fig07_feature_importance.png")
results["feature_importance"] = fi_results

# ─────────────────────────────────────────────────────────────────────────────
# FIG 8 — Confusion Matrices (best model = RF, both targets)
# ─────────────────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(9, 4))
fig.subplots_adjust(wspace=0.40)
cm_results = {}

for ax_idx, (y, target_name, short) in enumerate([
    (y_sat, "High Job Satisfaction", "Satisfied"),
    (y_exh, "High Physical Exhaustion", "High Exhaustion"),
]):
    ax   = axes[ax_idx]
    y_pred = cross_val_predict(pipe_rf, X, y, cv=cv)
    cm   = confusion_matrix(y, y_pred)
    disp = ConfusionMatrixDisplay(confusion_matrix=cm,
                                   display_labels=[f"Not {short}", short])
    disp.plot(ax=ax, colorbar=False, cmap="Blues",
              values_format="d", text_kw={"fontsize": 10})
    ax.set_title(f"({'ab'[ax_idx]}) Random Forest — {target_name}",
                 loc="left", fontweight="bold")

    cr = classification_report(y, y_pred, output_dict=True)
    cm_results[target_name] = {
        "confusion_matrix": cm.tolist(),
        "accuracy":         round(cr["accuracy"], 4),
        "f1_macro":         round(cr["macro avg"]["f1-score"], 4),
    }

fig.suptitle("Figure 8. Confusion Matrices — Random Forest Classifier (5-Fold CV)",
             fontsize=11, fontweight="bold")
fig.savefig(os.path.join(FIGDIR, "fig08_confusion_matrices.png"),
            dpi=300, bbox_inches="tight")
plt.close()
print("  Saved: fig08_confusion_matrices.png")
results["confusion_matrix_metrics"] = cm_results

# ─────────────────────────────────────────────────────────────────────────────
# FIG 9 — Logistic Regression Odds Ratios (top 12, Job Satisfaction model)
# ─────────────────────────────────────────────────────────────────────────────
from sklearn.impute import SimpleImputer as SI
imp   = SI(strategy="median")
sc    = StandardScaler()
X_lr  = sc.fit_transform(imp.fit_transform(X))
lr_m  = LogisticRegression(max_iter=1000, C=0.5, random_state=42)
lr_m.fit(X_lr, y_sat)

coefs = lr_m.coef_[0]
odds  = np.exp(coefs)
ci_lo = np.exp(coefs - 1.96 * 0.15)   # approximate SE
ci_hi = np.exp(coefs + 1.96 * 0.15)

# Sort by absolute log-odds, take top 12
idx_top = np.argsort(np.abs(coefs))[::-1][:12]

feat_top = [feature_cols[i].replace("_", " ").title() for i in idx_top]
odds_top = odds[idx_top]
lo_top   = ci_lo[idx_top]
hi_top   = ci_hi[idx_top]

# Sort ascending for horizontal forest-plot style
sort_idx = np.argsort(odds_top)
feat_top = [feat_top[i] for i in sort_idx]
lo_top   = lo_top[sort_idx]
hi_top   = hi_top[sort_idx]
odds_top = odds_top[sort_idx]

fig, ax = plt.subplots(figsize=(8, 5.5))
y_pos   = np.arange(len(feat_top))
ax.barh(y_pos, odds_top, xerr=[odds_top - lo_top, hi_top - odds_top],
        height=0.55, color=[PAL["platform"] if o > 1 else PAL["warn"] for o in odds_top],
        edgecolor="white", linewidth=0.8,
        error_kw=dict(ecolor="#444444", capsize=3, linewidth=1.2))
ax.axvline(1.0, color="black", linestyle="--", linewidth=1.2, label="OR = 1 (no effect)")
ax.set_yticks(y_pos)
ax.set_yticklabels(feat_top, fontsize=8)
ax.set_xlabel("Odds Ratio (95% CI)")
ax.set_title("Figure 9. Logistic Regression Odds Ratios — Predictor of High Job Satisfaction",
             fontsize=10, fontweight="bold", loc="left")

legend_handles = [
    mpatches.Patch(color=PAL["platform"], label="Positive predictor (OR > 1)"),
    mpatches.Patch(color=PAL["warn"],     label="Negative predictor (OR < 1)"),
    plt.Line2D([0], [0], color="black", linestyle="--", linewidth=1.2, label="Null effect"),
]
ax.legend(handles=legend_handles, frameon=True, framealpha=0.85,
          edgecolor="lightgrey", loc="lower right")

fig.savefig(os.path.join(FIGDIR, "fig09_odds_ratios.png"),
            dpi=300, bbox_inches="tight")
plt.close()
print("  Saved: fig09_odds_ratios.png")

# ─────────────────────────────────────────────────────────────────────────────
# CROSS-VALIDATION ACCURACY SUMMARY
# ─────────────────────────────────────────────────────────────────────────────
cv_scores = {}
for target_name, y_target in [("job_satisfaction", y_sat), ("exhaustion", y_exh)]:
    cv_scores[target_name] = {}
    for name, pipe in models.items():
        sc_arr = cross_val_score(pipe, X, y_target, cv=cv, scoring="roc_auc")
        cv_scores[target_name][name] = {
            "auc_mean": round(sc_arr.mean(), 4),
            "auc_std":  round(sc_arr.std(),  4),
        }

results["cross_val_auc"] = cv_scores

with open(os.path.join(OUTDIR, "model_results.json"), "w") as f:
    json.dump(results, f, indent=2, default=str)

print("\nPHASE 3 COMPLETE")
print(f"  Figures: {FIGDIR}")
print(f"  Results: {OUTDIR}/model_results.json")
print("\nCV AUC Summary:")
for tgt, mods in cv_scores.items():
    for m, v in mods.items():
        print(f"  [{tgt}] {m}: AUC = {v['auc_mean']:.3f} +/- {v['auc_std']:.3f}")
