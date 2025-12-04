import pandas as pd
import numpy as np
import os

DATA_PATH = "data/"
OUTPUT_PATH = "output/Final_Risk_Report.csv"

# -----------------------------------------------------
# 1. LOAD DATA
# -----------------------------------------------------
def load_data():
    try:
        profiles = pd.read_csv(DATA_PATH + "USER_PROFILES.csv")
        usage = pd.read_csv(DATA_PATH + "USAGE_LOGS.csv")
        tickets = pd.read_csv(DATA_PATH + "SUPPORT_TICKETS.csv")
        billing = pd.read_csv(DATA_PATH + "BILLING_STATUS.csv")
        return profiles, usage, tickets, billing
    except FileNotFoundError:
        print("❌ CSV files missing. Add them to /data folder.")
        return None, None, None, None

# -----------------------------------------------------
# 2. CLEAN + PREP DATA
# -----------------------------------------------------
def clean_data(profiles, usage, tickets, billing):
    profiles = profiles.drop_duplicates(subset="User_ID")

    usage["Log_Timestamp"] = pd.to_datetime(usage["Log_Timestamp"], errors="coerce")
    tickets["Date_Opened"] = pd.to_datetime(tickets["Date_Opened"], errors="coerce")
    billing["Last_Login_Date"] = pd.to_datetime(billing["Last_Login_Date"], errors="coerce")

    return profiles, usage, tickets, billing

# -----------------------------------------------------
# 3. FEATURE ENGINEERING – USAGE
# -----------------------------------------------------
def compute_usage_features(usage):
    current_start = pd.Timestamp("2025-11-23")
    current_end   = pd.Timestamp("2025-11-30")
    prev_start    = pd.Timestamp("2025-11-16")
    prev_end      = pd.Timestamp("2025-11-22")

    usage_current = usage[
        (usage["Log_Timestamp"] >= current_start) & 
        (usage["Log_Timestamp"] <= current_end)
    ].groupby("User_ID")["Session_Duration_Min"].sum().rename("current_usage")

    usage_prev = usage[
        (usage["Log_Timestamp"] >= prev_start) & 
        (usage["Log_Timestamp"] <= prev_end)
    ].groupby("User_ID")["Session_Duration_Min"].sum().rename("prev_usage")

    usage_df = pd.concat([usage_current, usage_prev], axis=1).fillna(0)

    usage_df["activity_drop"] = (
        1 - (usage_df["current_usage"] + 1e-6) / (usage_df["prev_usage"] + 1e-6)
    ).clip(0, 1)

    return usage_df.reset_index()

# -----------------------------------------------------
# 4. FEATURE ENGINEERING – SUPPORT TICKETS
# -----------------------------------------------------
def compute_ticket_features(tickets):
    current_start = pd.Timestamp("2025-11-23")
    current_end   = pd.Timestamp("2025-11-30")

    recent = tickets[
        (tickets["Date_Opened"] >= current_start) &
        (tickets["Date_Opened"] <= current_end)
    ].copy()

    recent["unresolved"] = recent["Status"].apply(
        lambda x: x not in ["Closed", "Resolved"]
    )

    df = recent.groupby("User_ID").agg(
        high_sev=("Severity", lambda s: ((s == "High") & recent.loc[s.index, "unresolved"]).sum()),
        med_sev=("Severity", lambda s: ((s == "Medium") & recent.loc[s.index, "unresolved"]).sum()),
        low_sev=("Severity", lambda s: ((s == "Low") & recent.loc[s.index, "unresolved"]).sum())
    ).reset_index()

    return df

# -----------------------------------------------------
# 5. FEATURE ENGINEERING – BILLING
# -----------------------------------------------------
def compute_billing_features(billing):
    current_start = pd.Timestamp("2025-11-23")
    current_end   = pd.Timestamp("2025-11-30")

    bill_recent = billing[
        (billing["Last_Login_Date"] >= current_start) &
        (billing["Last_Login_Date"] <= current_end)
    ]

    grouped = bill_recent.groupby("User_ID")

    df = pd.DataFrame({
        "User_ID": grouped.size().index,
        "failed_payment": grouped["Payment_Issue_Flag"].max(),
        "cancellation_requested": grouped["Cancellation_Requested"].max()
    }).reset_index(drop=True)

    return df

# -----------------------------------------------------
# 6. MERGE ALL FEATURES
# -----------------------------------------------------
def merge_features(profiles, usage_features, ticket_features, billing_features):

    df = profiles.merge(usage_features, on="User_ID", how="left")
    df = df.merge(ticket_features, on="User_ID", how="left")
    df = df.merge(billing_features, on="User_ID", how="left")

    df = df.fillna(0)
    return df

# -----------------------------------------------------
# 7. RISK SCORE CALCULATION
# -----------------------------------------------------
def calculate_risk(df):

    df["billing_issue"] = df["failed_payment"].astype(int)
    df.loc[df["cancellation_requested"] == 1, "billing_issue"] = 1

    df["support_issue"] = (
        df["high_sev"] * 1.0 + 
        df["med_sev"] * 0.5 + 
        df["low_sev"] * 0.2
    ).clip(0, 1)

    tier_map = {"Basic": 0.2, "Pro": 0.6, "Enterprise": 1.0}
    df["tier_score"] = df["Subscription_Tier"].map(tier_map).fillna(0.3)

    df["risk_score"] = (
        0.45 * df["activity_drop"] +
        0.25 * df["billing_issue"] +
        0.20 * df["support_issue"] +
        0.10 * df["tier_score"]
    ).clip(0, 1)

    df["risk_tier"] = pd.cut(
        df["risk_score"],
        bins=[0, 0.50, 0.75, 1.0],
        labels=["Tier 3 (Low)", "Tier 2 (Medium)", "Tier 1 (High)"]
    )

    def primary_reason(row):
        if row["cancellation_requested"] == 1:
            return "Cancellation Intent"
        if row["failed_payment"] == 1:
            return "Billing Failure"
        if row["support_issue"] > 0:
            return "Critical Ticket Unresolved"
        if row["activity_drop"] > 0.7:
            return "Severe Usage Drop"
        return "General Risk"

    df["primary_reason"] = df.apply(primary_reason, axis=1)
    return df

# -----------------------------------------------------
# 8. SAVE OUTPUT
# -----------------------------------------------------
def save_output(df):
    df = df.sort_values(["risk_score", "Monthly_Charge"], ascending=False)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"✅ Final_Risk_Report.csv saved → {OUTPUT_PATH}")

# -----------------------------------------------------
# MAIN PIPELINE
# -----------------------------------------------------
def main():
    profiles, usage, tickets, billing = load_data()

    if profiles is None:
        return

    profiles, usage, tickets, billing = clean_data(profiles, usage, tickets, billing)

    usage_features = compute_usage_features(usage)
    ticket_features = compute_ticket_features(tickets)
    billing_features = compute_billing_features(billing)

    df = merge_features(profiles, usage_features, ticket_features, billing_features)

    df = calculate_risk(df)

    save_output(df)
    print("🎉 Pipeline completed successfully.")

if __name__ == "__main__":
    main()
