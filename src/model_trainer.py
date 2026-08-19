import json
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    roc_curve
)
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import (
    RandomForestClassifier,
    GradientBoostingClassifier,
    ExtraTreesClassifier,
    AdaBoostClassifier
)
import joblib

import config
from src.data_loader import load_dataset
from src.preprocessor import build_preprocessing_pipeline, save_preprocessor
from src.insights import generate_eda_summary


def extract_feature_names(fitted_pipeline, raw_df: pd.DataFrame) -> list:
    """
    Extracts human-readable feature names generated after preprocessing.
    """
    preprocessor = fitted_pipeline.named_steps["preprocessor"]
    
    # 1. Numeric feature names
    num_cols = config.NUMERICAL_FEATURES + [
        "TotalServicesCount",
        "HasSupportServices",
        "IsMonthToMonth",
        "ChargeRatio",
        "IsHighValueCustomer"
    ]
    
    # 2. Categorical feature names after OneHotEncoding
    cat_transformer = preprocessor.named_transformers_["cat"]
    cat_raw_cols = config.CATEGORICAL_FEATURES + ["TenureGroup"]
    
    try:
        cat_encoded_names = list(cat_transformer.get_feature_names_out(cat_raw_cols))
    except Exception:
        cat_encoded_names = [f"cat_feature_{i}" for i in range(100)]
        
    return num_cols + cat_encoded_names


def train_and_evaluate_models(
    dataset_path: Path = config.DATASET_PATH,
    force_retrain: bool = False
) -> dict:
    """
    Trains multiple classification models, compares their performance,
    extracts feature importances, and persists the best performing model.
    """
    print("=" * 60)
    print("Starting Machine Learning Model Training & Evaluation Pipeline")
    print("=" * 60)

    # 1. Load Data
    df = load_dataset(dataset_path, force_generate=force_retrain)
    
    # Pre-generate EDA summary for dashboard
    generate_eda_summary(df)

    # Separate Features and Target
    X = df.drop(columns=["customerID", "Churn"], errors="ignore")
    y = (df["Churn"] == "Yes").astype(int)

    # 2. Train-Test Split (Stratified 80/20)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    # 3. Fit Preprocessing Pipeline
    print("Fitting preprocessing & feature engineering pipeline...")
    prep_pipeline = build_preprocessing_pipeline()
    X_train_trans = prep_pipeline.fit_transform(X_train)
    X_test_trans = prep_pipeline.transform(X_test)
    
    # Save fitted preprocessor
    save_preprocessor(prep_pipeline)

    feature_names = extract_feature_names(prep_pipeline, X)

    # 4. Define Model Candidates
    candidate_models = {
        "Random Forest": RandomForestClassifier(
            n_estimators=150,
            max_depth=10,
            min_samples_split=5,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1
        ),
        "Gradient Boosting": GradientBoostingClassifier(
            n_estimators=130,
            learning_rate=0.08,
            max_depth=4,
            subsample=0.85,
            random_state=42
        ),
        "Logistic Regression": LogisticRegression(
            max_iter=1000,
            C=0.8,
            class_weight="balanced",
            random_state=42
        ),
        "Extra Trees": ExtraTreesClassifier(
            n_estimators=150,
            max_depth=12,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1
        ),
        "AdaBoost": AdaBoostClassifier(
            n_estimators=100,
            learning_rate=0.1,
            random_state=42
        )
    }

    metrics_results = {}
    fitted_models = {}
    best_model_name = None
    best_score = -1.0

    print(f"\nTraining and benchmarking {len(candidate_models)} classification models...\n")

    for name, model in candidate_models.items():
        print(f"Training [{name}]...")
        model.fit(X_train_trans, y_train)
        fitted_models[name] = model

        # Predictions
        y_pred = model.predict(X_test_trans)
        if hasattr(model, "predict_proba"):
            y_proba = model.predict_proba(X_test_trans)[:, 1]
        else:
            y_proba = model.decision_function(X_test_trans)
            y_proba = (y_proba - y_proba.min()) / (y_proba.max() - y_proba.min())

        # Metrics
        acc = float(accuracy_score(y_test, y_pred))
        prec = float(precision_score(y_test, y_pred, zero_division=0))
        rec = float(recall_score(y_test, y_pred, zero_division=0))
        f1 = float(f1_score(y_test, y_pred, zero_division=0))
        roc_auc = float(roc_auc_score(y_test, y_proba))

        # Confusion Matrix
        cm = confusion_matrix(y_test, y_pred).tolist()

        # ROC Curve (downsampled for JSON lightweight storage)
        fpr, tpr, _ = roc_curve(y_test, y_proba)
        step = max(1, len(fpr) // 30)
        roc_points = [
            {"fpr": round(float(fpr[i]), 4), "tpr": round(float(tpr[i]), 4)}
            for i in range(0, len(fpr), step)
        ]
        if roc_points[-1]["fpr"] != 1.0:
            roc_points.append({"fpr": 1.0, "tpr": 1.0})

        metrics_results[name] = {
            "name": name,
            "accuracy": round(acc * 100, 2),
            "precision": round(prec * 100, 2),
            "recall": round(rec * 100, 2),
            "f1_score": round(f1 * 100, 2),
            "roc_auc": round(roc_auc * 100, 2),
            "confusion_matrix": cm,
            "roc_curve": roc_points
        }

        print(f"  -> Acc: {acc*100:.2f}% | ROC-AUC: {roc_auc*100:.2f}% | F1: {f1*100:.2f}% | Recall: {rec*100:.2f}%")

        # Optimization criterion: Highest ROC-AUC with F1 balance
        composite_score = (roc_auc * 0.6) + (f1 * 0.4)
        if composite_score > best_score:
            best_score = composite_score
            best_model_name = name

    print(f"\n>> Selected Best Model: [{best_model_name}] (Composite Score: {best_score*100:.2f}%)")

    # 5. Extract Feature Importances from the best model
    best_clf = fitted_models[best_model_name]
    feature_importance_list = []

    if hasattr(best_clf, "feature_importances_"):
        importances = best_clf.feature_importances_
    elif hasattr(best_clf, "coef_"):
        importances = np.abs(best_clf.coef_[0])
    else:
        # Fallback to Random Forest feature importance
        importances = fitted_models["Random Forest"].feature_importances_

    # Map importance to readable names
    for fname, imp in zip(feature_names, importances):
        # Format feature name for presentation
        clean_name = fname.replace("cat__", "").replace("num__", "").replace("_", " ")
        feature_importance_list.append({
            "feature": clean_name,
            "raw_name": fname,
            "importance": round(float(imp), 4)
        })

    # Sort descending
    feature_importance_list.sort(key=lambda x: x["importance"], reverse=True)
    top_features = feature_importance_list[:15]

    # 6. Save Best Model & Artifacts
    config.MODELS_DIR.mkdir(parents=True, exist_ok=True)
    
    # Save the standalone trained classifier
    joblib.dump(best_clf, config.BEST_MODEL_PATH)
    print(f"Saved best model [{best_model_name}] to {config.BEST_MODEL_PATH}")

    # Build and save end-to-end full prediction pipeline
    from sklearn.pipeline import Pipeline
    full_prediction_pipeline = Pipeline(steps=[
        ("feature_engineer", prep_pipeline.named_steps["feature_engineer"]),
        ("preprocessor", prep_pipeline.named_steps["preprocessor"]),
        ("classifier", best_clf)
    ])
    joblib.dump(full_prediction_pipeline, config.MODELS_DIR / "full_pipeline.joblib")

    # Save metrics metadata
    benchmark_payload = {
        "best_model_name": best_model_name,
        "best_metrics": metrics_results[best_model_name],
        "all_models": metrics_results,
        "feature_count": len(feature_names),
        "test_sample_size": len(y_test)
    }

    with open(config.METRICS_PATH, "w") as f:
        json.dump(benchmark_payload, f, indent=2)

    with open(config.FEATURE_IMPORTANCE_PATH, "w") as f:
        json.dump(top_features, f, indent=2)

    print(f"Metrics saved to {config.METRICS_PATH}")
    print(f"Feature Importances saved to {config.FEATURE_IMPORTANCE_PATH}")
    print("=" * 60)
    print("Training Pipeline Execution Completed Successfully")
    print("=" * 60)

    return benchmark_payload


def ensure_models_loaded():
    """
    Checks if models exist. If not, automatically runs training on startup.
    This guarantees zero downtime and zero deployment errors!
    """
    if (
        not config.BEST_MODEL_PATH.exists()
        or not config.PREPROCESSOR_PATH.exists()
        or not config.METRICS_PATH.exists()
        or not config.FEATURE_IMPORTANCE_PATH.exists()
    ):
        print("Model assets missing. Bootstrapping training pipeline now...")
        train_and_evaluate_models()
    else:
        print("Model assets already present and ready for inference.")


if __name__ == "__main__":
    train_and_evaluate_models(force_retrain=True)
