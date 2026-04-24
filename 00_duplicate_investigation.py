"""
Duplicate Investigation — Detailed Report
Shows exactly how duplicates were identified and categorized.
"""
import pandas as pd
import numpy as np
import json, os

INPUT = r"e:\SurveyNo2\Quantitative Data.xlsx"
OUTDIR = r"e:\SurveyNo2\outputs"

df = pd.read_excel(INPUT)
print(f"Raw shape: {df.shape}")

# ── Fix expenditure col ──
for c in df.columns:
    if "expenditure" in c.lower():
        df.rename(columns={c: "monthly_expenditure"}, inplace=True)
        break

report = {}

# ── 1. EXACT ROW DUPLICATES ───────────────────────────────────────────────
# We exclude timestamp columns (start, end) and respondent name when checking
# because two different submissions at different times with identical answers
# are considered duplicates (likely the same respondent re-entered).
id_excl = ["start", "end", "1. Name of respondent"]
subset = [c for c in df.columns if c not in id_excl]

dup_mask = df.duplicated(subset=subset, keep="first")
n_exact_dup = dup_mask.sum()
n_unique    = (~dup_mask).sum()

report["total_rows"] = int(len(df))
report["exact_duplicates"] = int(n_exact_dup)
report["unique_after_dedup"] = int(n_unique)
report["method"] = (
    "Duplicates were identified by comparing ALL columns EXCEPT "
    "'start', 'end', and '1. Name of respondent'. Two rows are considered "
    "exact duplicates if every single answer (area, age, gender, education, "
    "income, satisfaction, etc.) is identical — differing only in submission "
    "timestamp or name spelling. The FIRST occurrence is kept."
)

# ── 2. NAME-BASED DUPLICATES ──────────────────────────────────────────────
name_col = "1. Name of respondent"
name_dup_mask = df[name_col].duplicated(keep=False)
n_name_dup = name_dup_mask.sum()

# Show sample name duplicates
name_groups = df[name_dup_mask].groupby(name_col).size().sort_values(ascending=False).head(20)
report["name_duplicates_total_rows_with_dup_name"] = int(n_name_dup)
report["name_duplicates_unique_names"] = int(len(name_groups))
report["top_duplicated_names"] = {str(k): int(v) for k, v in name_groups.items()}

# ── 3. CROSS-CHECK: are name dups also content dups? ──────────────────────
# For each duplicated name, check if their answers are also identical
name_and_content = 0
name_only = 0
for name, grp in df[name_dup_mask].groupby(name_col):
    answers = grp.drop(columns=["start", "end", name_col], errors="ignore")
    if answers.drop_duplicates().shape[0] == 1:
        name_and_content += len(grp) - 1
    else:
        name_only += len(grp)

report["name_AND_content_duplicates"] = int(name_and_content)
report["name_only_diff_answers"] = int(name_only)

# ── 4. SURVEYOR DISTRIBUTION ─────────────────────────────────────────────
surveyor_counts = df["Surveyor"].value_counts().to_dict()
report["surveyor_submission_counts"] = {str(k): int(v) for k, v in surveyor_counts.items()}

# Duplicates per surveyor
df_with_flag = df.copy()
df_with_flag["is_dup"] = dup_mask
dup_by_surveyor = df_with_flag.groupby("Surveyor")["is_dup"].sum()
report["duplicates_per_surveyor"] = {str(k): int(v) for k, v in dup_by_surveyor.items()}

# ── 5. FAST SURVEYS ──────────────────────────────────────────────────────
df["start"] = pd.to_datetime(df["start"], errors="coerce")
df["end"]   = pd.to_datetime(df["end"],   errors="coerce")
df["duration_min"] = (df["end"] - df["start"]).dt.total_seconds() / 60
fast = (df["duration_min"] < 2).sum()
report["fast_surveys_under_2min"] = int(fast)
report["survey_duration_stats"] = {
    "mean_min": round(float(df["duration_min"].mean()), 2),
    "median_min": round(float(df["duration_min"].median()), 2),
    "min_min": round(float(df["duration_min"].min()), 2),
    "max_min": round(float(df["duration_min"].max()), 2),
}

# ── SAVE ──────────────────────────────────────────────────────────────────
with open(os.path.join(OUTDIR, "duplicate_report.json"), "w") as f:
    json.dump(report, f, indent=2, default=str)

print("\n=== DUPLICATE INVESTIGATION REPORT ===")
print(f"Total raw rows:           {report['total_rows']}")
print(f"Exact content duplicates: {report['exact_duplicates']}")
print(f"Unique rows retained:     {report['unique_after_dedup']}")
print(f"Rows with duplicate name: {report['name_duplicates_total_rows_with_dup_name']}")
print(f"  ...name+content dups:   {report['name_AND_content_duplicates']}")
print(f"  ...name-only (diff ans):{report['name_only_diff_answers']}")
print(f"Fast surveys (<2 min):    {report['fast_surveys_under_2min']}")
print(f"\nSurvey duration: mean={report['survey_duration_stats']['mean_min']:.1f}min, "
      f"median={report['survey_duration_stats']['median_min']:.1f}min")
print(f"\nDuplicates per surveyor:")
for s, c in report["duplicates_per_surveyor"].items():
    total = report["surveyor_submission_counts"].get(s, "?")
    print(f"  {s}: {c}/{total} duplicates")
print(f"\nTop duplicated names:")
for n, c in list(report["top_duplicated_names"].items())[:10]:
    print(f"  '{n}' appears {c} times")
print("\nSaved: outputs/duplicate_report.json")
