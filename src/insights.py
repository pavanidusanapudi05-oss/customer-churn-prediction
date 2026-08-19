import json
import pandas as pd
import numpy as np
from pathlib import Path
import config


def generate_eda_summary(df: pd.DataFrame, output_path: Path = config.EDA_SUMMARY_PATH) -> dict:
    """
    Computes aggregated statistical insights from the Telco dataset for high-speed dashboard rendering.
    """
    total_customers = int(len(df))
    churned_df = df[df["Churn"] == "Yes"]
    retained_df = df[df["Churn"] == "No"]
    
    churn_count = int(len(churned_df))
    retained_count = int(len(retained_df))
    churn_rate = round((churn_count / total_customers) * 100, 2)
    retention_rate = round((retained_count / total_customers) * 100, 2)
    
    avg_monthly_charges = round(float(df["MonthlyCharges"].mean()), 2)
    total_monthly_revenue = round(float(df["MonthlyCharges"].sum()), 2)
    monthly_revenue_at_risk = round(float(churned_df["MonthlyCharges"].sum()), 2)
    avg_tenure = round(float(df["tenure"].mean()), 1)

    # 1. Churn by Contract Type
    contract_group = df.groupby("Contract")["Churn"].value_counts(normalize=True).unstack().fillna(0)
    contract_counts = df.groupby("Contract")["Churn"].count()
    contract_data = {
        "labels": list(contract_group.index),
        "churn_rates": [round(float(val * 100), 1) for val in contract_group.get("Yes", pd.Series(0, index=contract_group.index))],
        "total_counts": [int(contract_counts.get(k, 0)) for k in contract_group.index]
    }

    # 2. Churn by Internet Service
    internet_group = df.groupby("InternetService")["Churn"].value_counts(normalize=True).unstack().fillna(0)
    internet_data = {
        "labels": list(internet_group.index),
        "churn_rates": [round(float(val * 100), 1) for val in internet_group.get("Yes", pd.Series(0, index=internet_group.index))]
    }

    # 3. Churn by Payment Method
    payment_group = df.groupby("PaymentMethod")["Churn"].value_counts(normalize=True).unstack().fillna(0)
    payment_data = {
        "labels": list(payment_group.index),
        "churn_rates": [round(float(val * 100), 1) for val in payment_group.get("Yes", pd.Series(0, index=payment_group.index))]
    }

    # 4. Tenure Cohort Distribution
    def tenure_bucket(t):
        if t <= 12: return "0 - 12 Mos"
        elif t <= 24: return "13 - 24 Mos"
        elif t <= 48: return "25 - 48 Mos"
        else: return "49 - 72 Mos"

    df_copy = df.copy()
    df_copy["TenureCohort"] = df_copy["tenure"].apply(tenure_bucket)
    cohort_order = ["0 - 12 Mos", "13 - 24 Mos", "25 - 48 Mos", "49 - 72 Mos"]
    cohort_churn = df_copy[df_copy["Churn"] == "Yes"]["TenureCohort"].value_counts().reindex(cohort_order, fill_value=0)
    cohort_retained = df_copy[df_copy["Churn"] == "No"]["TenureCohort"].value_counts().reindex(cohort_order, fill_value=0)

    tenure_data = {
        "labels": cohort_order,
        "churned": [int(x) for x in cohort_churn.values],
        "retained": [int(x) for x in cohort_retained.values]
    }

    # 5. Monthly Charges Range Breakdown
    charge_bins = [0, 35, 70, 90, 150]
    charge_labels = ["<$35 (Budget)", "$35-$70 (Basic)", "$70-$90 (Standard)", ">$90 (Premium)"]
    df_copy["ChargeTier"] = pd.cut(df_copy["MonthlyCharges"], bins=charge_bins, labels=charge_labels, right=False)
    charge_group = df_copy.groupby("ChargeTier", observed=False)["Churn"].value_counts(normalize=True).unstack().fillna(0)
    
    charge_data = {
        "labels": charge_labels,
        "churn_rates": [round(float(val * 100), 1) for val in charge_group.get("Yes", pd.Series(0, index=charge_labels))]
    }

    # 6. Support & Security Impact
    tech_group = df.groupby("TechSupport")["Churn"].value_counts(normalize=True).unstack().fillna(0)
    security_group = df.groupby("OnlineSecurity")["Churn"].value_counts(normalize=True).unstack().fillna(0)
    
    service_impact = {
        "tech_support": {
            "labels": list(tech_group.index),
            "churn_rates": [round(float(v * 100), 1) for v in tech_group.get("Yes", pd.Series(0, index=tech_group.index))]
        },
        "online_security": {
            "labels": list(security_group.index),
            "churn_rates": [round(float(v * 100), 1) for v in security_group.get("Yes", pd.Series(0, index=security_group.index))]
        }
    }

    # 7. Senior Citizen Churn
    senior_group = df.groupby("SeniorCitizen")["Churn"].value_counts(normalize=True).unstack().fillna(0)
    senior_data = {
        "labels": ["Non-Senior (Age < 65)", "Senior Citizen (Age 65+)"],
        "churn_rates": [
            round(float(senior_group.loc[0, "Yes"] * 100), 1) if 0 in senior_group.index and "Yes" in senior_group.columns else 0.0,
            round(float(senior_group.loc[1, "Yes"] * 100), 1) if 1 in senior_group.index and "Yes" in senior_group.columns else 0.0
        ]
    }

    summary = {
        "kpis": {
            "total_customers": total_customers,
            "churn_count": churn_count,
            "retained_count": retained_count,
            "churn_rate": churn_rate,
            "retention_rate": retention_rate,
            "avg_monthly_charges": avg_monthly_charges,
            "total_monthly_revenue": total_monthly_revenue,
            "monthly_revenue_at_risk": monthly_revenue_at_risk,
            "avg_tenure_months": avg_tenure
        },
        "charts": {
            "contract": contract_data,
            "internet_service": internet_data,
            "payment_method": payment_data,
            "tenure_cohorts": tenure_data,
            "monthly_charge_tiers": charge_data,
            "service_impact": service_impact,
            "senior_citizen": senior_data
        }
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(summary, f, indent=2)

    print(f"EDA Summary successfully saved to {output_path}")
    return summary


def load_eda_summary(file_path: Path = config.EDA_SUMMARY_PATH) -> dict:
    """
    Loads precalculated EDA summary from JSON.
    """
    if not file_path.exists():
        from src.data_loader import load_dataset
        df = load_dataset()
        return generate_eda_summary(df, file_path)
    with open(file_path, "r") as f:
        return json.load(f)


if __name__ == "__main__":
    from data_loader import load_dataset
    df = load_dataset()
    summary = generate_eda_summary(df)
    print("KPIs:", summary["kpis"])
