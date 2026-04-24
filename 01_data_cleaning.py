"""
Phase 1 — Data Cleaning & Quality Control
Gig Economy Rider Survey — Karachi, N=600
Outputs: outputs/data_cleaned.csv, outputs/qc_report.json
"""

import pandas as pd
import numpy as np
import json, os

INPUT  = r"e:\SurveyNo2\Quantitative Data.xlsx"
OUTDIR = r"e:\SurveyNo2\outputs"
os.makedirs(OUTDIR, exist_ok=True)

print("Loading data …")
df = pd.read_excel(INPUT)
print(f"  Raw shape: {df.shape}")
qc = {}

# ── 1. RENAME COLUMNS ──────────────────────────────────────────────────────
rename = {
    "start": "survey_start", "end": "survey_end",
    "Surveyor": "surveyor",
    "Area of the survey?": "area_of_survey", "Area": "area",
    "_Geopoint_latitude": "lat", "_Geopoint_longitude": "lon",
    "_Geopoint_altitude": "altitude", "_Geopoint_precision": "gps_precision",
    "1. Name of respondent": "name",
    "2. Age group": "age_group", "3. Gender": "gender",
    "4. Education level": "education", "5. Marital status": "marital_status",
    "6. Do you have any children": "has_children",
    "(If yes) Number of children": "num_children",
    "7. Do you live with your family (e.g. parents/spouse/children)": "lives_with_family",
    "8. If you live with family, how many people (including you) are in your household": "household_size",
    "9. Family type (household structure)": "family_type",
    "10. Current Area of residence": "residence_area",
    "11. Did you migrate from another city to work here": "migrant",
    "If yes, Which City?": "migrant_city",
    "What was the reason of migration? ": "migration_reason",
    "12. If yes, do you send part of your earnings back to your family in your home city": "sends_remittance",
    "13. Is this rider work your full-time occupation or part-time/secondary": "job_type",
    "How did you become aware of the profession?": "awareness_channel",
    "14. Are you employed (with a formal contract) or working as a platform contractor": "employment_type",
    "If Employed (hired by a company), Which Company?": "employer_company",
    "15. Organization or platform name (Select one or write if \"Other\")": "platform_name",
    "16. On a typical workday, how many hours do you work as a rider": "daily_hours",
    "17. How many days per week do you usually work": "days_per_week",
    "18. How much choice do you have in setting your work schedule (hours/days)": "schedule_autonomy",
    "19. How often do you feel physically exhausted after a shift": "physical_exhaustion",
    "20. How often do you feel mentally stressed or anxious because of your work": "mental_stress",
    "21. How often do you feel frustrated or burned out by your work": "burnout",
    "22. Since starting this rider job, which health problems have you experienced (Select all that apply)/Back pain or stiffness": "health_back",
    "22. Since starting this rider job, which health problems have you experienced (Select all that apply)/Shoulder/arm or wrist pain": "health_shoulder",
    "22. Since starting this rider job, which health problems have you experienced (Select all that apply)/Neck pain or stiffness": "health_neck",
    "22. Since starting this rider job, which health problems have you experienced (Select all that apply)/Knee or leg pain": "health_knee",
    "22. Since starting this rider job, which health problems have you experienced (Select all that apply)/Persistent cough or breathing issues": "health_breathing",
    "22. Since starting this rider job, which health problems have you experienced (Select all that apply)/Throat irritation (from pollution)": "health_throat",
    "22. Since starting this rider job, which health problems have you experienced (Select all that apply)/No health problems attributable to work": "health_none",
    "23. What is your average monthly income from this rider work (after any platform fees)": "monthly_income",
    "24. What is your household's average monthly expenditure on basic needs (food, rent, bills)": "monthly_expenditure",
    "25. Is your income sufficient to cover household expenses": "income_sufficient",
    "26. How often can you save money from your earnings each month": "savings_frequency",
    "27. If you save money, about how much do you typically save per month": "monthly_savings",
    "28. Are your earnings relatively fixed or do they vary each month": "income_variability",
    "29. Which of the following job benefits do you receive (Select all that apply)/Health insurance or medical coverage": "benefit_health_ins",
    "29. Which of the following job benefits do you receive (Select all that apply)/Accident or disability insurance": "benefit_accident_ins",
    "29. Which of the following job benefits do you receive (Select all that apply)/Paid sick leave or paid vacation": "benefit_paid_leave",
    "29. Which of the following job benefits do you receive (Select all that apply)/Overtime pay or bonuses": "benefit_overtime",
    "29. Which of the following job benefits do you receive (Select all that apply)/Pension or retirement contribution": "benefit_pension",
    "29. Which of the following job benefits do you receive (Select all that apply)/None of the above": "benefit_none",
    "30. Do you feel this job provides a decent livelihood for you and your family to meet your expenses": "decent_livelihood",
    "31. Do you intend to continue working as a rider for the next 1-2 years": "intend_to_stay",
    "32. Do you feel that your work is closely monitored or controlled by the employer/app": "monitored",
    "34. Can you stop working (e.g. log off) at any time during a shift if you need to": "can_logoff",
    "36. If you want to take an unscheduled day off (no-show), how easy is it": "unscheduled_off_ease",
    "37. If you decline tasks or deliveries, do you face any penalties (e.g. reduced work allocation)": "penalty_for_decline",
    "38a. Have you experienced any incidents while working?": "had_incidents",
    "38b. If yes Which of the following?/Verbal harassment from customers or restaurant staff": "incident_verbal",
    "38b. If yes Which of the following?/Physical threats or assault by others (road users, bystanders) ": "incident_physical",
    "38b. If yes Which of the following?/Fines or harassment by traffic police (tickets, harassment) ": "incident_police",
    "38b. If yes Which of the following?/Aggressive behavior from other road users (car/bus drivers, security guards) ": "incident_road_aggr",
    "38c. How often do you experience the following while working": "incident_frequency",
    "39. What was your main reason for choosing this job (Select one)": "main_reason",
    "40. Would you prefer a Conventional fixed-schedule job (e.g. 9am-5pm) instead of this gig work": "prefers_fixed_job",
    "41. How would you rate the job security of this work": "job_security_rating",
    "42. How satisfied are you overall with this job": "job_satisfaction",
    "43. Would you recommend this job to other riders/friends": "would_recommend",
    "44. If you had opportunities for more income or stability, would you consider leaving this job": "would_leave_for_better",
    "45. Which improvement would most enhance your work life (Choose one)": "desired_improvement",
    "46. How long have you been working as a rider": "tenure",
    "47. Do you have any other job or source of income": "has_other_income",
    "Do you have any other job or source of income? (What source)": "other_income_source",
    "What time do you prefer to work? /Morning ": "shift_morning",
    "What time do you prefer to work? /Afternoon": "shift_afternoon",
    "What time do you prefer to work? /Evening": "shift_evening",
    "What time do you prefer to work? /Night": "shift_night",
    "What time do you prefer to work? /After Mid-Night": "shift_midnight",
}
# Fix columns with special unicode characters (curly apostrophes etc.)
for c in df.columns:
    if "expenditure" in c.lower():
        df.rename(columns={c: "monthly_expenditure"}, inplace=True)
        break

# Only rename columns that exist
rename = {k: v for k, v in rename.items() if k in df.columns}
df.rename(columns=rename, inplace=True)

# ── 2. DROP JUNK / DUPLICATE COLUMNS ───────────────────────────────────────
drop_cols = [
    "Geopoint",
    "14. Are you employed (with a formal contract) or working as a platform contractor2",
    "26. How often can you save money from your earnings each month3",
    "33. Can you choose your own work hours and days freely",
    "Q. In which areas do you usually deliver orders? (Select all that apply)",
    "38b. If yes Which of the following?",
    "What time do you prefer to work? ",
    "29. Which of the following job benefits do you receive (Select all that apply)",
    "22. Since starting this rider job, which health problems have you experienced (Select all that apply)",
]
df.drop(columns=[c for c in drop_cols if c in df.columns], inplace=True)

# ── 3. DUPLICATES ───────────────────────────────────────────────────────────
id_excl  = ["survey_start", "survey_end", "name"]
dup_sub  = [c for c in df.columns if c not in id_excl]
dup_rows = df.duplicated(subset=dup_sub, keep="first").sum()
dup_name = df["name"].duplicated(keep=False).sum() if "name" in df.columns else 0

df["survey_start"] = pd.to_datetime(df["survey_start"], errors="coerce")
df["survey_end"]   = pd.to_datetime(df["survey_end"],   errors="coerce")
df["survey_duration_min"] = (df["survey_end"] - df["survey_start"]).dt.total_seconds() / 60
fast = (df["survey_duration_min"] < 2).sum()

qc["duplicates"] = {
    "exact_row_duplicates": int(dup_rows),
    "name_duplicates":      int(dup_name),
    "fast_surveys_lt2min":  int(fast),
}
df.drop_duplicates(subset=dup_sub, keep="first", inplace=True)
print(f"  Duplicates removed: {dup_rows} | Fast surveys: {fast}")

# ── 4. OUTLIER WINSORISATION ────────────────────────────────────────────────
bounds = {
    "daily_hours": (0, 24), "days_per_week": (0, 7),
    "monthly_income": (0, 300_000), "monthly_expenditure": (0, 500_000),
    "household_size": (1, 30), "num_children": (0, 20),
}
outlier_counts = {}
for col, (lo, hi) in bounds.items():
    if col in df.columns:
        out = int(((df[col] < lo) | (df[col] > hi)).sum())
        outlier_counts[col] = out
        df[col] = df[col].clip(lo, hi)
qc["outliers_winsorised"] = outlier_counts
print(f"  Outliers winsorised: {outlier_counts}")

# ── 5. MISSING VALUE REPORT ─────────────────────────────────────────────────
miss_pct = (df.isnull().sum() / len(df) * 100).round(2)
qc["missing_pct"] = miss_pct[miss_pct > 0].to_dict()

# Fill non-structural missing with mode
fill_mode = [
    "age_group", "education", "marital_status", "job_type",
    "employment_type", "schedule_autonomy", "physical_exhaustion",
    "mental_stress", "burnout", "income_sufficient", "savings_frequency",
    "income_variability", "job_satisfaction", "job_security_rating",
    "would_recommend", "tenure",
]
for col in fill_mode:
    if col in df.columns and df[col].isnull().any():
        mode = df[col].mode()
        if not mode.empty:
            df[col] = df[col].fillna(mode[0])

# ── 6. STANDARDISE EMPLOYMENT TYPE ─────────────────────────────────────────
if "employment_type" in df.columns:
    platform_kws = ["platform", "freelance", "contractor", "per task"]
    employed_kws = ["employed", "formal", "contract", "company", "hired"]
    def classify_emp(val):
        if pd.isna(val): return np.nan
        v = str(val).lower()
        if any(k in v for k in platform_kws): return "Platform Worker"
        if any(k in v for k in employed_kws): return "Formally Employed"
        return "Platform Worker"
    df["employment_type_clean"] = df["employment_type"].apply(classify_emp)

# ── 7. ORDINAL ENCODINGS (LIKERT) ───────────────────────────────────────────
likert_freq = {"Never": 1, "Rarely": 2, "Sometimes": 3, "Often": 4, "Always": 5}
likert_sat  = {"Very dissatisfied": 1, "Dissatisfied": 2, "Neutral": 3, "Satisfied": 4, "Very satisfied": 5}
likert_sec  = {"Very low": 1, "Low": 2, "Medium": 3, "High": 4, "Very high": 5}

for col, mapping in [
    ("physical_exhaustion", likert_freq), ("mental_stress", likert_freq),
    ("burnout", likert_freq), ("job_satisfaction", likert_sat),
    ("job_security_rating", likert_sec),
]:
    if col in df.columns:
        df[f"{col}_score"] = df[col].map(mapping)

# ── 8. FEATURE ENGINEERING ──────────────────────────────────────────────────
if "monthly_income" in df.columns and "monthly_expenditure" in df.columns:
    df["net_income"]     = df["monthly_income"] - df["monthly_expenditure"]
    df["income_surplus"] = (df["net_income"] >= 0).astype(int)

if "daily_hours" in df.columns and "days_per_week" in df.columns:
    df["weekly_hours"] = df["daily_hours"] * df["days_per_week"]

health_cols = [c for c in ["health_back","health_shoulder","health_neck",
                            "health_knee","health_breathing","health_throat"] if c in df.columns]
if health_cols:
    df["health_burden_score"] = df[health_cols].fillna(0).sum(axis=1)

ben_cols = [c for c in ["benefit_health_ins","benefit_accident_ins",
                         "benefit_paid_leave","benefit_overtime","benefit_pension"] if c in df.columns]
if ben_cols:
    df["benefits_count"] = df[ben_cols].fillna(0).sum(axis=1)

wbe_cols = [c for c in ["physical_exhaustion_score","mental_stress_score","burnout_score"] if c in df.columns]
if wbe_cols:
    df["wellbeing_stress_index"] = df[wbe_cols].sum(axis=1) / (5 * len(wbe_cols))

# ── 9. SAVE ─────────────────────────────────────────────────────────────────
qc["final_shape"] = {"rows": int(df.shape[0]), "cols": int(df.shape[1])}
df.to_csv(os.path.join(OUTDIR, "data_cleaned.csv"), index=False, encoding="utf-8")
with open(os.path.join(OUTDIR, "qc_report.json"), "w") as f:
    json.dump(qc, f, indent=2, default=str)

print(f"\nPHASE 1 COMPLETE  shape: {df.shape}")
print(f"  Saved: {OUTDIR}/data_cleaned.csv")
print(f"  Saved: {OUTDIR}/qc_report.json")
