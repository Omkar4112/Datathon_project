Purpose

This project identifies high-risk SaaS users likely to churn in the next 48 hours.

It generates:

Final_Risk_Report.csv → sorted list of high-risk users

Power BI dashboard (once data is available)

🔧 How the Pipeline Works
1️⃣ Load Data

Reads:

USER_PROFILES.csv

USAGE_LOGS.csv

SUPPORT_TICKETS.csv

BILLING_STATUS.csv

2️⃣ Clean Data

Removes duplicates

Converts timestamps

Treats missing usage as zero

3️⃣ Feature Engineering

Creates metrics:

Current 7-day usage (Nov 23–30)

Previous 7-day usage (Nov 16–22)

Activity drop %

Unresolved ticket severity

Failed payments

Cancellation requested

Subscription tier score

4️⃣ Risk Score (0–1)
0.45 × Activity Drop
0.25 × Billing Issue
0.20 × Support Issue
0.10 × Subscription Tier

5️⃣ Risk Tiering

≥ 0.75 → Tier 1 (High)

0.50–0.75 → Tier 2 (Medium)

< 0.50 → Tier 3 (Low)

6️⃣ Output

Creates:

output/Final_Risk_Report.csv


Sorted by:

Risk Score (descending)

Monthly Charge (descending)

🤖 Automation Blueprint
🔁 Daily Schedule

Run run_churn_analysis.py every day at 06:00 AM.

Example (Linux cron):

0 6 * * * /usr/bin/python3 /path/to/churn_project/run_churn_analysis.py

📤 Notification (when implemented)

After the script finishes:

Upload Final_Risk_Report.csv to shared storage

Email Retention Manager (or Slack notification)

🔄 Fully Automated Flow
6:00 AM → Script Runs →
 → Loads new data
 → Computes features + risk
 → Saves Final_Risk_Report.csv
 → Notifies Retention Team

🧪 Running the Script (Once CSVs Are Available)
cd churn_project
python run_churn_analysis.py

📊 Power BI Dashboard

Once the CSV exists:

Open Power BI Desktop

Import output/Final_Risk_Report.csv

Build visuals:

Risk Score distribution

Tier breakdown

Activity drop bar chart

Unresolved tickets

High-risk user table