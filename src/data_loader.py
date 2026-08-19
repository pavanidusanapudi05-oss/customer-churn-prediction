import numpy as np
import pandas as pd
from pathlib import Path
import config


def generate_realistic_telco_data(num_samples: int = 7043, random_state: int = 42) -> pd.DataFrame:
    """
    Generates a realistic Telco Customer Churn dataset matching the IBM Telco Churn structure
    and empirical statistical distributions.
    """
    np.random.seed(random_state)

    # Demographics
    genders = np.random.choice(["Male", "Female"], size=num_samples)
    senior_citizens = np.random.choice([0, 1], size=num_samples, p=[0.838, 0.162])
    partners = np.random.choice(["Yes", "No"], size=num_samples, p=[0.483, 0.517])
    dependents = np.where(partners == "Yes", 
                          np.random.choice(["Yes", "No"], size=num_samples, p=[0.55, 0.45]), 
                          np.random.choice(["Yes", "No"], size=num_samples, p=[0.10, 0.90]))

    # Tenure (Months with company)
    tenure_distribution = np.random.exponential(scale=30, size=num_samples)
    tenure = np.clip(np.round(tenure_distribution), 1, 72).astype(int)

    # Phone Services
    phone_service = np.random.choice(["Yes", "No"], size=num_samples, p=[0.903, 0.097])
    multiple_lines = []
    for ps in phone_service:
        if ps == "No":
            multiple_lines.append("No phone service")
        else:
            multiple_lines.append(np.random.choice(["Yes", "No"], p=[0.47, 0.53]))
    multiple_lines = np.array(multiple_lines)

    # Internet Services
    internet_service = np.random.choice(["DSL", "Fiber optic", "No"], size=num_samples, p=[0.344, 0.440, 0.216])
    
    online_security = []
    online_backup = []
    device_protection = []
    tech_support = []
    streaming_tv = []
    streaming_movies = []

    for iserv in internet_service:
        if iserv == "No":
            online_security.append("No internet service")
            online_backup.append("No internet service")
            device_protection.append("No internet service")
            tech_support.append("No internet service")
            streaming_tv.append("No internet service")
            streaming_movies.append("No internet service")
        else:
            # DSL / Fiber optic customers
            online_security.append(np.random.choice(["Yes", "No"], p=[0.37, 0.63]))
            online_backup.append(np.random.choice(["Yes", "No"], p=[0.44, 0.56]))
            device_protection.append(np.random.choice(["Yes", "No"], p=[0.44, 0.56]))
            tech_support.append(np.random.choice(["Yes", "No"], p=[0.37, 0.63]))
            streaming_tv.append(np.random.choice(["Yes", "No"], p=[0.49, 0.51]))
            streaming_movies.append(np.random.choice(["Yes", "No"], p=[0.50, 0.50]))

    # Contract & Billing
    # Tenure influences contract type
    contracts = []
    for t in tenure:
        if t < 12:
            contracts.append(np.random.choice(["Month-to-month", "One year", "Two year"], p=[0.88, 0.09, 0.03]))
        elif t < 36:
            contracts.append(np.random.choice(["Month-to-month", "One year", "Two year"], p=[0.45, 0.35, 0.20]))
        else:
            contracts.append(np.random.choice(["Month-to-month", "One year", "Two year"], p=[0.20, 0.35, 0.45]))
    contracts = np.array(contracts)

    paperless_billing = np.random.choice(["Yes", "No"], size=num_samples, p=[0.592, 0.408])
    payment_methods = np.random.choice(
        ["Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"],
        size=num_samples,
        p=[0.336, 0.229, 0.219, 0.216]
    )

    # Monthly Charges calculation based on subscribed services
    monthly_charges = []
    for i in range(num_samples):
        base_charge = 18.0
        if phone_service[i] == "Yes":
            base_charge += 12.0
            if multiple_lines[i] == "Yes":
                base_charge += 10.0
        if internet_service[i] == "DSL":
            base_charge += 25.0
        elif internet_service[i] == "Fiber optic":
            base_charge += 45.0
        
        if online_security[i] == "Yes": base_charge += 8.0
        if online_backup[i] == "Yes": base_charge += 8.0
        if device_protection[i] == "Yes": base_charge += 8.0
        if tech_support[i] == "Yes": base_charge += 8.0
        if streaming_tv[i] == "Yes": base_charge += 10.0
        if streaming_movies[i] == "Yes": base_charge += 10.0

        # Add small random noise
        base_charge += np.random.uniform(-3.0, 3.0)
        monthly_charges.append(round(max(18.25, base_charge), 2))
    
    monthly_charges = np.array(monthly_charges)
    total_charges = np.round(monthly_charges * tenure + np.random.uniform(-10.0, 10.0, size=num_samples), 2)
    total_charges = np.maximum(total_charges, monthly_charges)

    # Realistic Churn Probability Model
    churn_logits = (
        -1.5
        + (contracts == "Month-to-month") * 1.6
        + (contracts == "One year") * (-0.4)
        + (contracts == "Two year") * (-1.5)
        + (internet_service == "Fiber optic") * 0.85
        + (internet_service == "No") * (-0.75)
        + (payment_methods == "Electronic check") * 0.8
        + (senior_citizens == 1) * 0.4
        + (np.array(online_security) == "No") * 0.45
        + (np.array(tech_support) == "No") * 0.5
        + (paperless_billing == "Yes") * 0.35
        + (partners == "No") * 0.2
        + (dependents == "No") * 0.25
        - (tenure / 12.0) * 0.5
        + (monthly_charges / 50.0) * 0.3
    )

    churn_prob = 1 / (1 + np.exp(-churn_logits))
    churn = np.where(np.random.rand(num_samples) < churn_prob, "Yes", "No")

    # Customer ID
    customer_ids = [f"CUST-{10000 + i}" for i in range(num_samples)]

    df = pd.DataFrame({
        "customerID": customer_ids,
        "gender": genders,
        "SeniorCitizen": senior_citizens,
        "Partner": partners,
        "Dependents": dependents,
        "tenure": tenure,
        "PhoneService": phone_service,
        "MultipleLines": multiple_lines,
        "InternetService": internet_service,
        "OnlineSecurity": online_security,
        "OnlineBackup": online_backup,
        "DeviceProtection": device_protection,
        "TechSupport": tech_support,
        "StreamingTV": streaming_tv,
        "StreamingMovies": streaming_movies,
        "Contract": contracts,
        "PaperlessBilling": paperless_billing,
        "PaymentMethod": payment_methods,
        "MonthlyCharges": monthly_charges,
        "TotalCharges": total_charges,
        "Churn": churn
    })

    return df


def load_dataset(dataset_path: Path = config.DATASET_PATH, force_generate: bool = False) -> pd.DataFrame:
    """
    Loads the dataset from disk or generates a fresh dataset if missing.
    Ensures consistency and valid types.
    """
    if not dataset_path.exists() or force_generate:
        print(f"Generating realistic dataset at {dataset_path}...")
        df = generate_realistic_telco_data()
        dataset_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(dataset_path, index=False)
        print(f"Dataset successfully created with shape {df.shape}")
    else:
        df = pd.read_csv(dataset_path)

    # Ensure TotalCharges is numeric
    if "TotalCharges" in df.columns:
        df["TotalCharges"] = pd.to_numeric(df["TotalCharges"].astype(str).str.strip(), errors="coerce")
        # Impute missing values with MonthlyCharges * tenure
        missing_mask = df["TotalCharges"].isna()
        df.loc[missing_mask, "TotalCharges"] = df.loc[missing_mask, "MonthlyCharges"] * df.loc[missing_mask, "tenure"].clip(lower=1)

    return df


def create_sample_batch_csv(sample_path: Path = config.SAMPLE_BATCH_PATH, num_samples: int = 50) -> pd.DataFrame:
    """
    Generates a sample batch CSV file without the target 'Churn' column for upload testing.
    """
    df = generate_realistic_telco_data(num_samples=num_samples, random_state=99)
    # Remove ground truth Churn column
    batch_df = df.drop(columns=["Churn"])
    sample_path.parent.mkdir(parents=True, exist_ok=True)
    batch_df.to_csv(sample_path, index=False)
    print(f"Sample batch CSV created at {sample_path} with {len(batch_df)} rows")
    return batch_df


if __name__ == "__main__":
    df = load_dataset(force_generate=True)
    print("Dataset Info:")
    print(df.info())
    print("\nClass distribution:")
    print(df["Churn"].value_counts(normalize=True))
    create_sample_batch_csv()
