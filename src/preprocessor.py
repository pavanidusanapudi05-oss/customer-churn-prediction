import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
import joblib
from pathlib import Path
import config


class ChurnFeatureEngineer(BaseEstimator, TransformerMixin):
    """
    Custom transformer for engineering churn-specific features.
    """
    def __init__(self):
        pass

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        # Create deep copy to avoid modifying original dataframe
        df = X.copy()
        if isinstance(df, dict):
            df = pd.DataFrame([df])
        elif not isinstance(df, pd.DataFrame):
            df = pd.DataFrame(df)

        # Ensure all standard categorical features exist with sensible defaults
        default_categoricals = {
            "gender": "Female",
            "Partner": "No",
            "Dependents": "No",
            "PhoneService": "Yes",
            "MultipleLines": "No",
            "InternetService": "Fiber optic",
            "OnlineSecurity": "No",
            "OnlineBackup": "No",
            "DeviceProtection": "No",
            "TechSupport": "No",
            "StreamingTV": "No",
            "StreamingMovies": "No",
            "Contract": "Month-to-month",
            "PaperlessBilling": "Yes",
            "PaymentMethod": "Electronic check"
        }
        for col, default_val in default_categoricals.items():
            if col not in df.columns:
                df[col] = default_val
            else:
                df[col] = df[col].fillna(default_val).astype(str)

        # Ensure all standard numerical features exist
        if "SeniorCitizen" not in df.columns:
            df["SeniorCitizen"] = 0
        else:
            df["SeniorCitizen"] = pd.to_numeric(df["SeniorCitizen"], errors="coerce").fillna(0).astype(int)

        if "tenure" not in df.columns:
            df["tenure"] = 1
        else:
            df["tenure"] = pd.to_numeric(df["tenure"], errors="coerce").fillna(1).astype(int)

        if "MonthlyCharges" not in df.columns:
            df["MonthlyCharges"] = 65.0
        else:
            df["MonthlyCharges"] = pd.to_numeric(df["MonthlyCharges"], errors="coerce").fillna(65.0).astype(float)

        # 1. Clean TotalCharges if needed
        if "TotalCharges" in df.columns:
            df["TotalCharges"] = pd.to_numeric(df["TotalCharges"].astype(str).str.strip(), errors="coerce")
            missing_mask = df["TotalCharges"].isna()
            if missing_mask.any():
                df.loc[missing_mask, "TotalCharges"] = (
                    df.loc[missing_mask, "MonthlyCharges"].astype(float) * 
                    df.loc[missing_mask, "tenure"].astype(float).clip(lower=1)
                )
        else:
            df["TotalCharges"] = df["MonthlyCharges"].astype(float) * df["tenure"].astype(float).clip(lower=1)

        # 2. Tenure Grouping
        def get_tenure_group(t):
            if t <= 12:
                return "0-12m"
            elif t <= 24:
                return "13-24m"
            elif t <= 48:
                return "25-48m"
            else:
                return "49-72m"

        df["TenureGroup"] = df["tenure"].apply(get_tenure_group)

        # 3. Total Services Opted Count
        service_cols = [
            "PhoneService", "MultipleLines", "OnlineSecurity", "OnlineBackup",
            "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies"
        ]
        
        service_count = np.zeros(len(df))
        for col in service_cols:
            if col in df.columns:
                service_count += (df[col] == "Yes").astype(int)
        
        # Add internet service count if active
        if "InternetService" in df.columns:
            service_count += (df["InternetService"].isin(["DSL", "Fiber optic"])).astype(int)

        df["TotalServicesCount"] = service_count

        # 4. Critical Support Services Flag
        has_security = (df["OnlineSecurity"] == "Yes") if "OnlineSecurity" in df.columns else False
        has_support = (df["TechSupport"] == "Yes") if "TechSupport" in df.columns else False
        df["HasSupportServices"] = (has_security | has_support).astype(int)

        # 5. Short Term Contract Flag
        if "Contract" in df.columns:
            df["IsMonthToMonth"] = (df["Contract"] == "Month-to-month").astype(int)
        else:
            df["IsMonthToMonth"] = 0

        # 6. Charge Ratio (MonthlyCharges / TotalCharges)
        df["ChargeRatio"] = df["MonthlyCharges"] / (df["TotalCharges"] + 1.0)

        # 7. High Value Flag
        df["IsHighValueCustomer"] = (df["MonthlyCharges"] > 70.0).astype(int)

        return df


def build_preprocessing_pipeline() -> Pipeline:
    """
    Builds the complete scikit-learn preprocessing pipeline.
    """
    # Raw categorical features + engineered categoricals
    cat_features = config.CATEGORICAL_FEATURES + ["TenureGroup"]
    
    # Raw numerical features + engineered numerics
    num_features = config.NUMERICAL_FEATURES + [
        "TotalServicesCount",
        "HasSupportServices",
        "IsMonthToMonth",
        "ChargeRatio",
        "IsHighValueCustomer"
    ]

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), num_features),
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_features)
        ],
        remainder="drop"
    )

    full_pipeline = Pipeline(steps=[
        ("feature_engineer", ChurnFeatureEngineer()),
        ("preprocessor", preprocessor)
    ])

    return full_pipeline


def save_preprocessor(pipeline: Pipeline, file_path: Path = config.PREPROCESSOR_PATH):
    """
    Saves the preprocessor pipeline to disk.
    """
    file_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, file_path)
    print(f"Preprocessor successfully saved to {file_path}")


def load_preprocessor(file_path: Path = config.PREPROCESSOR_PATH) -> Pipeline:
    """
    Loads preprocessor pipeline from disk.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Preprocessor file not found at {file_path}")
    return joblib.load(file_path)


if __name__ == "__main__":
    from data_loader import load_dataset
    df = load_dataset()
    X = df.drop(columns=["customerID", "Churn"], errors="ignore")
    pipe = build_preprocessing_pipeline()
    X_trans = pipe.fit_transform(X)
    print(f"Transformed features shape: {X_trans.shape}")
    save_preprocessor(pipe)
