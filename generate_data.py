import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import json

np.random.seed(42)
random.seed(42)

# ── CONFIG ──────────────────────────────────────────────────
N = 800  # submissions

LINES_OF_BUSINESS = {
    "Workers' Compensation": 0.28,
    "Commercial Property":   0.22,
    "General Liability":     0.20,
    "Commercial Auto":       0.15,
    "Professional Liability":0.10,
    "Cyber Liability":       0.05,
}

REGIONS = {
    "Northeast": 0.25,
    "Southeast": 0.18,
    "Midwest":   0.20,
    "Southwest": 0.15,
    "West":      0.22,
}

UNDERWRITERS = [
    "Sarah Chen", "Marcus Williams", "Priya Patel",
    "James O'Brien", "Anika Sharma", "David Park"
]

BUSINESS_TYPES = [
    "Manufacturing", "Retail", "Healthcare", "Technology",
    "Construction", "Hospitality", "Transportation", "Education",
    "Real Estate", "Food & Beverage"
]

NAICS_MAP = {
    "Manufacturing":    "33",
    "Retail":           "44",
    "Healthcare":       "62",
    "Technology":       "51",
    "Construction":     "23",
    "Hospitality":      "72",
    "Transportation":   "48",
    "Education":        "61",
    "Real Estate":      "53",
    "Food & Beverage":  "72",
}

STATUSES = ["Bound", "Quoted", "Declined", "Pending", "Referred"]
STATUS_WEIGHTS = [0.30, 0.28, 0.18, 0.14, 0.10]

DOCUMENT_TYPES = [
    "Loss Run Report", "ACORD Application", "Financial Statement",
    "Inspection Report", "Prior Policy", "Schedule of Values"
]

# ── HELPER FUNCTIONS ─────────────────────────────────────────
def weighted_choice(d):
    keys = list(d.keys())
    weights = list(d.values())
    return np.random.choice(keys, p=weights)

def generate_dates(n, start="2024-01-01", end="2024-12-31"):
    start_dt = datetime.strptime(start, "%Y-%m-%d")
    end_dt   = datetime.strptime(end,   "%Y-%m-%d")
    delta = (end_dt - start_dt).days
    return [start_dt + timedelta(days=random.randint(0, delta)) for _ in range(n)]

# ── GENERATE SUBMISSIONS ─────────────────────────────────────
submission_dates = generate_dates(N)
submission_dates.sort()

lobs        = [weighted_choice(LINES_OF_BUSINESS) for _ in range(N)]
regions     = [weighted_choice(REGIONS)           for _ in range(N)]
underwriters= [random.choice(UNDERWRITERS)        for _ in range(N)]
businesses  = [random.choice(BUSINESS_TYPES)      for _ in range(N)]
statuses    = list(np.random.choice(STATUSES, size=N, p=STATUS_WEIGHTS))

# Premium: varies by LOB and business type
BASE_PREMIUM = {
    "Workers' Compensation": (15000, 80000),
    "Commercial Property":   (20000, 150000),
    "General Liability":     (8000,  60000),
    "Commercial Auto":       (5000,  40000),
    "Professional Liability":(12000, 90000),
    "Cyber Liability":       (10000, 70000),
}

# Risk score: 1-10 (higher = riskier)
LOB_RISK_BASE = {
    "Workers' Compensation": 5.5,
    "Commercial Property":   4.8,
    "General Liability":     4.2,
    "Commercial Auto":       5.0,
    "Professional Liability":3.8,
    "Cyber Liability":       6.2,
}

BUSINESS_RISK_MOD = {
    "Manufacturing":    1.3,
    "Retail":           0.9,
    "Healthcare":       1.1,
    "Technology":       0.85,
    "Construction":     1.4,
    "Hospitality":      1.0,
    "Transportation":   1.25,
    "Education":        0.8,
    "Real Estate":      0.95,
    "Food & Beverage":  1.05,
}

rows = []
for i in range(N):
    lob     = lobs[i]
    region  = regions[i]
    uw      = underwriters[i]
    biz     = businesses[i]
    status  = statuses[i]
    sub_dt  = submission_dates[i]

    # Premium
    pmin, pmax = BASE_PREMIUM[lob]
    premium = round(np.random.uniform(pmin, pmax), -2)

    # GWP only if bound
    gwp = premium if status == "Bound" else 0

    # Risk score
    base_risk = LOB_RISK_BASE[lob]
    mod       = BUSINESS_RISK_MOD[biz]
    risk_score = round(min(10, max(1, np.random.normal(base_risk * mod, 1.2))), 1)

    # Loss ratio (only for Bound policies; higher risk = higher loss ratio tendency)
    if status == "Bound":
        base_lr = 0.35 + (risk_score / 10) * 0.45
        loss_ratio = round(min(1.5, max(0.05, np.random.normal(base_lr, 0.12))), 3)
        claims_count = int(np.random.poisson(risk_score * 0.4))
        total_claims = round(premium * loss_ratio, -1)
    else:
        loss_ratio   = None
        claims_count = 0
        total_claims = 0

    # Time to quote (days) — Bound/Quoted only
    if status in ["Bound", "Quoted"]:
        ttq_base = {"Bound": 4, "Quoted": 6}.get(status, 7)
        time_to_quote = max(1, int(np.random.normal(ttq_base + risk_score * 0.3, 2)))
    else:
        time_to_quote = None

    # Documents submitted
    doc_count = random.randint(2, 6)
    docs_submitted = ", ".join(random.sample(DOCUMENT_TYPES, doc_count))

    # Document completeness score (0-100)
    completeness = random.randint(55, 100) if status != "Declined" else random.randint(30, 75)

    # Quote date
    if status in ["Bound", "Quoted"] and time_to_quote:
        quote_dt = sub_dt + timedelta(days=time_to_quote)
    else:
        quote_dt = None

    # Bind date
    bind_dt = (quote_dt + timedelta(days=random.randint(1, 10))) if status == "Bound" and quote_dt else None

    # AOV (avg order value proxy = premium per policy)
    aov = premium

    rows.append({
        "Submission_ID":         f"SUB-{10000 + i}",
        "Submission_Date":       sub_dt.strftime("%Y-%m-%d"),
        "Quote_Date":            quote_dt.strftime("%Y-%m-%d") if quote_dt else "",
        "Bind_Date":             bind_dt.strftime("%Y-%m-%d")  if bind_dt  else "",
        "Underwriter":           uw,
        "Line_of_Business":      lob,
        "Business_Type":         biz,
        "NAICS_Code":            NAICS_MAP[biz] + str(random.randint(10, 99)),
        "Region":                region,
        "Status":                status,
        "Submission_Premium":    premium,
        "GWP":                   gwp,
        "Risk_Score":            risk_score,
        "Loss_Ratio":            loss_ratio if loss_ratio is not None else "",
        "Total_Claims":          total_claims,
        "Claims_Count":          claims_count,
        "Time_to_Quote_Days":    time_to_quote if time_to_quote is not None else "",
        "Documents_Submitted":   docs_submitted,
        "Doc_Completeness_Score":completeness,
        "AOV":                   aov,
    })

df = pd.DataFrame(rows)

# ── DERIVED / CALCULATED FIELDS ──────────────────────────────
df["Month"]          = pd.to_datetime(df["Submission_Date"]).dt.strftime("%Y-%m")
df["Quarter"]        = pd.to_datetime(df["Submission_Date"]).dt.to_period("Q").astype(str)
df["Is_Bound"]       = (df["Status"] == "Bound").astype(int)
df["Profit_Margin"]  = df.apply(
    lambda r: round((1 - float(r["Loss_Ratio"])) * 100, 1) if r["Loss_Ratio"] != "" else "", axis=1
)
df["Risk_Band"] = pd.cut(
    df["Risk_Score"],
    bins=[0, 3.5, 5.5, 7.5, 10],
    labels=["Low", "Medium", "High", "Critical"]
)

# ── SUMMARY STATS ────────────────────────────────────────────
bound = df[df["Status"] == "Bound"]

print("=" * 55)
print("DATASET SUMMARY")
print("=" * 55)
print(f"Total Submissions:        {len(df)}")
print(f"Bound Policies:           {len(bound)}")
print(f"Hit Ratio:                {len(bound)/len(df)*100:.1f}%")
print(f"Total GWP:               ${bound['GWP'].sum():,.0f}")
print(f"Avg Premium (Bound):     ${bound['Submission_Premium'].mean():,.0f}")
print(f"Avg Loss Ratio:           {bound['Loss_Ratio'].astype(float).mean():.1%}")
print(f"Avg Time-to-Quote:        {pd.to_numeric(df['Time_to_Quote_Days'], errors='coerce').mean():.1f} days")
print(f"Avg Doc Completeness:     {df['Doc_Completeness_Score'].mean():.1f}%")
print()
print("─ GWP by LOB ─")
print(bound.groupby("Line_of_Business")["GWP"].sum().sort_values(ascending=False).apply(lambda x: f"${x:,.0f}"))
print()
print("─ Hit Ratio by Region ─")
print(df.groupby("Region").apply(lambda x: f"{(x['Status']=='Bound').mean()*100:.1f}%"))

# ── EXPORT ───────────────────────────────────────────────────
df.to_csv("/home/claude/insurance_submissions.csv", index=False)
print("\n✅ Dataset saved: insurance_submissions.csv")
print(f"   Rows: {len(df)} | Columns: {len(df.columns)}")