# Insurance Submission & Underwriting Analytics — FY 2024

End-to-end insurance data analytics project covering submission intake, loss ratio analysis, underwriter performance, risk segmentation, and document intelligence across 800 submissions, 6 Lines of Business, and 5 US Regions for FY 2024.

**Live Dashboard:** [View on Looker Studio](https://datastudio.google.com/reporting/a1df1531-fde4-41e0-bb39-f24a20ca01a3)

---

## Project Overview

This project simulates a real insurance carrier's submission analytics pipeline. Starting from raw data engineering in Python through to an interactive Looker Studio dashboard, it covers the full analytics lifecycle that modern InsurTech underwriting platforms rely on for decision-making.

The dataset models real-world insurance workflows including submission triage, risk scoring, loss ratio monitoring, underwriter benchmarking, and document completeness tracking — all key signals in commercial insurance underwriting operations.

**Portfolio Summary**

| Metric | Value |
|---|---|
| Total Submissions | 800 |
| Gross Written Premium (GWP) | $11.7M |
| Hit Ratio (Submission to Bind) | 29.5% |
| Average Loss Ratio | 56.1% |
| Average Time-to-Quote | 6.0 days |
| Average Document Completeness | 73.2% |
| Lines of Business | 6 |
| Regions | 5 |

---

## Project Structure

```
insurance-analysis/
│
├── generate_data.py              # Data engineering pipeline
├── eda_pipeline.py               # EDA, KPI analysis, and visualization
├── insurance_submissions.csv     # Generated dataset (800 rows, 25 features)
├── outputs/                      # Generated chart PNGs
│   ├── fig1_kpi_header.png
│   ├── fig2_monthly_trend.png
│   ├── fig3_lob_analysis.png
│   ├── fig4_risk_underwriter.png
│   ├── fig5_regional_docs.png
│   └── fig6_insights.png
└── README.md
```

---

## File Breakdown

### generate_data.py
The data engineering script. Generates 800 realistic insurance submission records with 25 features including submission premiums, GWP, loss ratios, risk scores, NAICS business classifications, underwriter assignments, regional data, document completeness scores, and time-to-quote metrics.

Key design decisions:
- LOB-specific premium ranges and risk base scores
- Business type risk modifiers that influence loss ratio distributions
- Document completeness correlated with bind probability
- Realistic status distribution: Bound, Quoted, Declined, Pending, Referred

The output CSV (`insurance_submissions.csv`) is uploaded to Google Sheets and connected directly to the Looker Studio dashboard as a live data source.

### eda_pipeline.py
The analysis and visualization script. Loads the dataset, calculates all portfolio KPIs, and generates 6 publication-quality chart panels using Matplotlib. This layer validates and extends the insights shown in the Looker Studio dashboard.

Charts generated:
- KPI summary header (GWP, hit ratio, loss ratio, TTQ, doc completeness)
- Monthly submission volume and GWP trend (dual-axis)
- Line of Business performance: GWP, loss ratio, hit ratio side by side
- Risk segmentation and underwriter performance scatter matrix
- Regional portfolio analysis with doc completeness correlation
- Strategic insights summary with actionable recommendations

### insurance_submissions.csv
The generated dataset. 800 rows, 25 columns. Serves as both the input to the EDA pipeline and the data source for the Looker Studio dashboard via Google Sheets.

---

## Looker Studio Dashboard

**Link:** [Insurance Submission & Underwriting Analytics](https://datastudio.google.com/reporting/a1df1531-fde4-41e0-bb39-f24a20ca01a3)

The dashboard includes:
- KPI scorecard strip: Total Submissions, GWP, Claims Count, Risk Score, Doc Completeness, Time-to-Quote
- Monthly GWP trend (time series)
- Submission pipeline status (donut chart)
- GWP by Line of Business (bar chart)
- Regional portfolio performance: GWP and doc completeness (combo chart)
- Interactive filters: Region, Line of Business, Status

Data source: Google Sheets connected live to `insurance_submissions.csv`

---

## Key Findings

**Cyber Liability Risk Concentration**
Cyber Liability carries the highest average risk score (6.2) with the lowest hit rate (26.8%) in the portfolio. Recommend adding a supplemental risk questionnaire for tech-sector accounts before quoting.

**Regional Growth Opportunity**
Southeast and West regions both show hit rates above 31%, the highest in the portfolio. Allocating additional underwriter capacity to these regions is the clearest path to GWP growth.

**Document Completeness Drives Bind Rate**
Submissions scoring above 80% on document completeness bind at 2.3x the rate of incomplete submissions. Automating completeness scoring at intake would pre-triage low-probability files before they consume underwriter time.

**Time-to-Quote Bottleneck**
Average time-to-quote sits at 6.0 days against a 5-day target. Referred submissions average 9.2 days. Automated triage and document pre-fill could reduce TTQ by approximately 40%.

---

## Tech Stack

| Layer | Tools |
|---|---|
| Data Engineering | Python, NumPy, Pandas |
| Analysis and EDA | Pandas, Matplotlib |
| BI Dashboard | Google Looker Studio |
| Data Source | Google Sheets |
| Version Control | Git, GitHub |

---

## How to Run Locally

```bash
# 1. Install dependencies
pip install pandas numpy matplotlib

# 2. Generate the dataset
python generate_data.py

# 3. Run EDA pipeline (saves 6 PNGs to outputs/)
python eda_pipeline.py
```

---

## Domain Context

This project models core workflows used in InsurTech underwriting platforms:

- **Submission Intake:** Document completeness scoring, appetite triage, status tracking
- **Risk Scoring:** LOB and business-type risk models, band segmentation (Low, Medium, High, Critical)
- **Portfolio Analytics:** GWP tracking, loss ratio monitoring, hit ratio optimization
- **Underwriter Intelligence:** Performance benchmarking, throughput analysis, TTQ optimization

---

Built by Rahul Mishra · Data Analyst

