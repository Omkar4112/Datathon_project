1️⃣ Load the Data

Open Power BI Desktop

Click Get Data → Text/CSV

Select:

output/Final_Risk_Report.csv


Click Load

2️⃣ Create Required Visuals
📌 A. Risk Score Distribution (Histogram)

Visual: Histogram / Column Chart

Axis: risk_score

Value: count of user_id

📌 B. Risk Tier Breakdown (Donut Chart)

Visual: Donut Chart

Legend: risk_tier

Values: count of user_id

📌 C. Activity Drop – Top Users (Bar Chart)

Visual: Bar Chart

Axis: user_id

Value: activity_drop

Filter: show Top 20 by activity drop

📌 D. KPI Cards

Add two KPI cards:

Billing Issues

Field: billing_issue

Aggregation: Count of rows where billing_issue = 1

Cancellation Requests

Field: cancellation_requested

Aggregation: Count of True

📌 E. High-Risk User Table

Visual: Table

Fields:

user_id

risk_score

risk_tier

primary_reason

monthly_charge

Sort: risk_score descending

3️⃣ Recommended Dashboard Layout
 -------------------------------
|   KPI Billing   |  KPI Cancel |
|-------------------------------|
|  Donut Chart (Tier Breakdown) |
|-------------------------------|
| Histogram (Risk Score Dist.)  |
|-------------------------------|
| Bar Chart (Activity Drop)     |
|-------------------------------|
| User Table (High-Risk Users)  |
 -------------------------------

4️⃣ Optional Enhancements

Add conditional formatting:
risk_score → gradient red/yellow/green

Add slicers:

Tier

Subscription Level

Add tooltip visual showing:

Current usage

Previous usage

Ticket severity