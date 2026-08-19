import os
from pathlib import Path

# Base Directories
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
MODELS_DIR = BASE_DIR / "models"
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"

# File Paths
DATASET_PATH = RAW_DATA_DIR / "telco_customer_churn.csv"
SAMPLE_BATCH_PATH = DATA_DIR / "sample_batch_predict.csv"

BEST_MODEL_PATH = MODELS_DIR / "best_model.joblib"
PREPROCESSOR_PATH = MODELS_DIR / "preprocessor.joblib"
METRICS_PATH = MODELS_DIR / "model_metrics.json"
EDA_SUMMARY_PATH = MODELS_DIR / "eda_summary.json"
FEATURE_IMPORTANCE_PATH = MODELS_DIR / "feature_importance.json"

# Create necessary directories
for directory in [DATA_DIR, RAW_DATA_DIR, MODELS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Risk Level Thresholds
RISK_THRESHOLDS = {
    "LOW": 0.25,
    "MEDIUM": 0.50,
    "HIGH": 0.75,
    "CRITICAL": 1.00
}

# Features Specification
CATEGORICAL_FEATURES = [
    "gender",
    "Partner",
    "Dependents",
    "PhoneService",
    "MultipleLines",
    "InternetService",
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
    "StreamingTV",
    "StreamingMovies",
    "Contract",
    "PaperlessBilling",
    "PaymentMethod"
]

NUMERICAL_FEATURES = [
    "SeniorCitizen",
    "tenure",
    "MonthlyCharges",
    "TotalCharges"
]

TARGET_FEATURE = "Churn"

# Server Configuration
PORT = int(os.environ.get("PORT", 5000))
DEBUG = os.environ.get("FLASK_DEBUG", "False").lower() in ["true", "1", "t"]
HOST = os.environ.get("FLASK_HOST", "0.0.0.0")
SECRET_KEY = os.environ.get("SECRET_KEY", "churn-prediction-enterprise-key-2026")
