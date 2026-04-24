"""Export cleaned data as JSON for the dashboard."""
import pandas as pd, json, os, numpy as np

df = pd.read_csv(r"e:\SurveyNo2\outputs\data_cleaned.csv")
OUTDIR = r"e:\SurveyNo2\dashboard\data"
os.makedirs(OUTDIR, exist_ok=True)

# Helper
def vc(col, order=None):
    c = df[col].value_counts()
    if order:
        c = c.reindex([o for o in order if o in c.index])
    return {"labels": c.index.tolist(), "values": c.values.tolist()}

def find_col(kw):
    return next((c for c in df.columns if kw.lower() in c.lower()), None)

N = len(df)
data = {"total_respondents": N}

# Demographics
data["age"] = vc("age_group")
data["education"] = vc("education")
data["employment_type"] = vc("employment_type_clean")
data["marital_status"] = vc("marital_status")
data["job_type"] = vc("job_type")
data["migration"] = vc("migrant")

# Working conditions
data["daily_hours"] = {
    "mean": round(float(df["daily_hours"].mean()), 1),
    "median": round(float(df["daily_hours"].median()), 1),
    "values": df["daily_hours"].dropna().tolist()
}
data["days_per_week"] = vc("days_per_week")
data["schedule_autonomy"] = vc("schedule_autonomy")

# Income
for grp in ["Platform Worker", "Formally Employed"]:
    g = df[df["employment_type_clean"]==grp]
    key = grp.lower().replace(" ", "_")
    data[f"income_{key}"] = {
        "mean": round(float(g["monthly_income"].mean()), 0),
        "median": round(float(g["monthly_income"].median()), 0),
        "values": g["monthly_income"].dropna().tolist()
    }

data["net_income"] = {
    "mean": round(float(df["net_income"].mean()), 0),
    "pct_deficit": round(float((df["net_income"] < 0).mean() * 100), 1),
    "values": df["net_income"].dropna().tolist()
}
data["income_sufficient"] = vc("income_sufficient")
data["savings_frequency"] = vc("savings_frequency")
data["income_variability"] = vc("income_variability")

# Health
hmap = {"health_back":"Back Pain","health_shoulder":"Shoulder/Arm",
        "health_neck":"Neck Pain","health_knee":"Knee/Leg",
        "health_breathing":"Breathing","health_throat":"Throat"}
data["health_prevalence"] = {
    "labels": list(hmap.values()),
    "values": [round(df[k].fillna(0).mean()*100, 1) for k in hmap if k in df.columns]
}

for col in ["physical_exhaustion","mental_stress","burnout"]:
    data[col] = vc(col, ["Never","Rarely","Sometimes","Often","Always"])

data["wellbeing_stress_index"] = {
    "mean": round(float(df["wellbeing_stress_index"].mean()), 3),
    "by_type": {}
}
for grp in ["Platform Worker","Formally Employed"]:
    g = df[df["employment_type_clean"]==grp]["wellbeing_stress_index"].dropna()
    data["wellbeing_stress_index"]["by_type"][grp] = {
        "mean": round(float(g.mean()), 3),
        "median": round(float(g.median()), 3),
        "values": [round(v,3) for v in g.tolist()]
    }

# Benefits
bmap = {"benefit_health_ins":"Health Ins.","benefit_accident_ins":"Accident Ins.",
        "benefit_paid_leave":"Paid Leave","benefit_overtime":"Overtime/Bonus",
        "benefit_pension":"Pension"}
data["benefits"] = {"labels": list(bmap.values()), "platform": [], "employed": []}
for k in bmap:
    if k in df.columns:
        data["benefits"]["platform"].append(
            round(df[df["employment_type_clean"]=="Platform Worker"][k].fillna(0).mean()*100, 1))
        data["benefits"]["employed"].append(
            round(df[df["employment_type_clean"]=="Formally Employed"][k].fillna(0).mean()*100, 1))

# Job perceptions
data["job_satisfaction"] = vc("job_satisfaction",
    ["Very dissatisfied","Dissatisfied","Neutral","Satisfied","Very satisfied"])
data["job_security"] = vc("job_security_rating",
    ["Very low","Low","Medium","High","Very high"])
data["tenure"] = vc("tenure")
data["incidents"] = vc("had_incidents")

pf_col = find_col("prefer")
if pf_col:
    c = df[pf_col].value_counts()
    data["prefers_fixed_job"] = {"labels": c.index.tolist(), "values": c.values.tolist()}

# Model results
with open(r"e:\SurveyNo2\outputs\model_results.json") as f:
    data["model_results"] = json.load(f)

with open(r"e:\SurveyNo2\outputs\stats_results.json") as f:
    stats = json.load(f)
    data["chi_square"] = stats.get("chi_square_tests", {})
    data["mann_whitney"] = stats.get("mann_whitney_tests", {})

# KPI cards
data["kpi"] = {
    "avg_income": round(float(df["monthly_income"].mean()), 0),
    "avg_hours_day": round(float(df["daily_hours"].mean()), 1),
    "pct_satisfied": round(float((df["job_satisfaction_score"]>=4).mean()*100), 1),
    "pct_high_stress": round(float((df["wellbeing_stress_index"]>=0.6).mean()*100), 1),
    "pct_deficit": round(float((df["net_income"]<0).mean()*100), 1),
    "avg_health_burden": round(float(df["health_burden_score"].mean()), 2),
}

# Convert any numpy types
class NpEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (np.integer,)): return int(obj)
        if isinstance(obj, (np.floating,)): return float(obj)
        if isinstance(obj, np.ndarray): return obj.tolist()
        return super().default(obj)

with open(os.path.join(OUTDIR, "dashboard_data.json"), "w") as f:
    json.dump(data, f, indent=2, cls=NpEncoder)

print(f"Dashboard data exported: {os.path.join(OUTDIR, 'dashboard_data.json')}")
print(f"Keys: {list(data.keys())}")
