import json
import pandas as pd
import numpy as np
import joblib
from pathlib import Path
import config
from src.model_trainer import ensure_models_loaded


class ChurnPredictor:
    """
    Production-grade inference engine for Customer Churn Prediction.
    Provides single prediction, batch scoring, risk driver attribution,
    and retention recommendation generation.
    """
    def __init__(self):
        self._model = None
        self._preprocessor = None
        self._full_pipeline = None
        self._feature_importances = None
        self.load_artifacts()

    def load_artifacts(self):
        """Loads model and preprocessor artifacts, bootstrapping them if missing."""
        ensure_models_loaded()
        
        full_pipeline_path = config.MODELS_DIR / "full_pipeline.joblib"
        if full_pipeline_path.exists():
            self._full_pipeline = joblib.load(full_pipeline_path)
        else:
            self._model = joblib.load(config.BEST_MODEL_PATH)
            self._preprocessor = joblib.load(config.PREPROCESSOR_PATH)

        if config.FEATURE_IMPORTANCE_PATH.exists():
            with open(config.FEATURE_IMPORTANCE_PATH, "r") as f:
                self._feature_importances = json.load(f)

    def _determine_risk_level(self, probability: float) -> tuple[str, str, str]:
        """
        Maps probability to risk tier, badge color class, and icon indicator.
        """
        if probability < config.RISK_THRESHOLDS["LOW"]:
            return "Low", "emerald", "check-circle"
        elif probability < config.RISK_THRESHOLDS["MEDIUM"]:
            return "Medium", "amber", "alert-circle"
        elif probability < config.RISK_THRESHOLDS["HIGH"]:
            return "High", "orange", "alert-triangle"
        else:
            return "Critical", "rose", "shield-alert"

    def _extract_risk_factors(self, data: dict, probability: float) -> list[dict]:
        """
        Analyzes customer attributes to pinpoint high-risk drivers and protective anchors.
        """
        factors = []
        
        # 1. Contract Analysis
        contract = data.get("Contract", "Month-to-month")
        if contract == "Month-to-month":
            factors.append({
                "factor": "Month-to-Month Contract",
                "impact": "High Risk (+)",
                "type": "negative",
                "description": "Short-term contracts have a 3.4x higher churn rate compared to long-term commitments."
            })
        elif contract in ["One year", "Two year"]:
            factors.append({
                "factor": f"{contract} Commitment",
                "impact": "Protective (-)",
                "type": "positive",
                "description": "Longer contract commitment significantly stabilizes customer lifetime."
            })

        # 2. Tenure Analysis
        tenure = int(data.get("tenure", 1))
        if tenure <= 6:
            factors.append({
                "factor": "Early Lifecycle (Tenure ≤ 6 mos)",
                "impact": "High Risk (+)",
                "type": "negative",
                "description": "First 6 months are the highest risk window for customer onboarding drop-off."
            })
        elif tenure >= 36:
            factors.append({
                "factor": f"High Customer Loyalty ({tenure} mos)",
                "impact": "Protective (-)",
                "type": "positive",
                "description": "Established long-term customer with proven brand stickiness."
            })

        # 3. Support & Security
        tech_support = data.get("TechSupport", "No")
        online_security = data.get("OnlineSecurity", "No")
        if tech_support == "No" and online_security == "No":
            factors.append({
                "factor": "No Tech Support & No Security",
                "impact": "Moderate Risk (+)",
                "type": "negative",
                "description": "Customers without value-added security/support services churn 2.1x more frequently."
            })
        elif tech_support == "Yes" and online_security == "Yes":
            factors.append({
                "factor": "Subscribed to Tech Support & Security",
                "impact": "Protective (-)",
                "type": "positive",
                "description": "High engagement with support products creates strong product lock-in."
            })

        # 4. Payment Method
        payment = data.get("PaymentMethod", "")
        if "Electronic check" in payment:
            factors.append({
                "factor": "Electronic Check Billing",
                "impact": "Moderate Risk (+)",
                "type": "negative",
                "description": "Electronic check users experience higher billing friction and higher churn."
            })
        elif "automatic" in payment.lower():
            factors.append({
                "factor": "Automated Payment Setup",
                "impact": "Protective (-)",
                "type": "positive",
                "description": "Automatic recurring payments reduce involuntary and impulse churn."
            })

        # 5. Monthly Charges
        monthly = float(data.get("MonthlyCharges", 0.0))
        if monthly > 85.0:
            factors.append({
                "factor": f"High Monthly Bill (${monthly:.2f}/mo)",
                "impact": "Moderate Risk (+)",
                "type": "negative",
                "description": "High monthly billing makes customer sensitive to competitor pricing."
            })

        # 6. Internet Service
        internet = data.get("InternetService", "")
        if internet == "Fiber optic" and tech_support == "No":
            factors.append({
                "factor": "Fiber Optic without Tech Support",
                "impact": "High Risk (+)",
                "type": "negative",
                "description": "Fiber customers who encounter technical hurdles without dedicated support churn at elevated rates."
            })

        return factors

    def _generate_retention_recommendations(self, data: dict, probability: float, risk_level: str) -> list[dict]:
        """
        Generates contextual, actionable business retention interventions.
        """
        recs = []

        if risk_level in ["High", "Critical"]:
            # Contract intervention
            if data.get("Contract") == "Month-to-month":
                recs.append({
                    "action": "Contract Upgrade Incentive",
                    "priority": "Urgent",
                    "strategy": "Offer a 15% discount or 2 free months on upgrading to an Annual Contract.",
                    "potential_risk_reduction": "High (-25% to -35% churn risk)"
                })
            
            # Support bundle
            if data.get("TechSupport") != "Yes" or data.get("OnlineSecurity") != "Yes":
                recs.append({
                    "action": "Complimentary Value-Add Bundle",
                    "priority": "High",
                    "strategy": "Provide 3 months free Premium Tech Support & Online Security pack.",
                    "potential_risk_reduction": "Moderate (-15% to -20% churn risk)"
                })
            
            # Payment conversion
            if "automatic" not in str(data.get("PaymentMethod", "")).lower():
                recs.append({
                    "action": "Autopay Enrollment Incentive",
                    "priority": "Medium",
                    "strategy": "Offer a $10 one-time bill credit for enabling Automated Bank Transfer or Credit Card billing.",
                    "potential_risk_reduction": "Moderate (-10% to -15% churn risk)"
                })

            # High bill concierge
            if float(data.get("MonthlyCharges", 0)) > 75.0:
                recs.append({
                    "action": "Proactive Account Review & Loyalty Discount",
                    "priority": "Urgent",
                    "strategy": "Have a retention specialist conduct a proactive plan review to optimize their service bundle.",
                    "potential_risk_reduction": "Significant (-20% to -30% churn risk)"
                })

        elif risk_level == "Medium":
            recs.append({
                "action": "Quarterly Loyalty Engagement",
                "priority": "Medium",
                "strategy": "Send a customer appreciation offer and survey to identify any latent satisfaction issues.",
                "potential_risk_reduction": "Moderate (-10% churn risk)"
            })
            if data.get("Contract") == "Month-to-month":
                recs.append({
                    "action": "Annual Contract Pitch",
                    "priority": "Medium",
                    "strategy": "Highlight cost savings associated with annual subscription commitments.",
                    "potential_risk_reduction": "High (-25% churn risk)"
                })
        else:
            recs.append({
                "action": "Maintain Gold-Standard Service",
                "priority": "Low",
                "strategy": "Customer is highly satisfied and stable. Continue regular service touchpoints and recommend referral program.",
                "potential_risk_reduction": "Baseline Maintained"
            })

        return recs

    def predict_single(self, customer_data: dict) -> dict:
        """
        Executes end-to-end churn prediction for a single customer payload.
        """
        # Format into single-row DataFrame
        df = pd.DataFrame([customer_data])
        
        # In case customerID is present, drop it
        inference_df = df.drop(columns=["customerID", "Churn"], errors="ignore")

        # Run pipeline
        if self._full_pipeline is not None:
            proba = float(self._full_pipeline.predict_proba(inference_df)[0, 1])
            pred_binary = int(self._full_pipeline.predict(inference_df)[0])
        else:
            X_trans = self._preprocessor.transform(inference_df)
            proba = float(self._model.predict_proba(X_trans)[0, 1])
            pred_binary = int(self._model.predict(X_trans)[0])

        prob_percent = round(proba * 100, 1)
        risk_level, color, icon = self._determine_risk_level(proba)
        
        risk_factors = self._extract_risk_factors(customer_data, proba)
        retention_recs = self._generate_retention_recommendations(customer_data, proba, risk_level)

        return {
            "churn_prediction": "Likely to Churn" if proba >= 0.50 else "Likely to Stay",
            "is_churn": bool(proba >= 0.50),
            "churn_probability": prob_percent,
            "retention_probability": round(100.0 - prob_percent, 1),
            "risk_level": risk_level,
            "risk_color": color,
            "risk_icon": icon,
            "risk_factors": risk_factors,
            "retention_recommendations": retention_recs,
            "customer_profile": customer_data
        }

    def predict_batch(self, df: pd.DataFrame) -> dict:
        """
        Executes high-throughput batch prediction on a customer DataFrame.
        """
        batch_df = df.copy()
        cust_ids = batch_df["customerID"].tolist() if "customerID" in batch_df.columns else [f"CUST-{i+1}" for i in range(len(batch_df))]
        
        inference_df = batch_df.drop(columns=["customerID", "Churn"], errors="ignore")

        if self._full_pipeline is not None:
            probabilities = self._full_pipeline.predict_proba(inference_df)[:, 1]
        else:
            X_trans = self._preprocessor.transform(inference_df)
            probabilities = self._model.predict_proba(X_trans)[:, 1]

        predictions = ["Likely to Churn" if p >= 0.50 else "Likely to Stay" for p in probabilities]
        prob_percentages = [round(float(p * 100), 1) for p in probabilities]
        
        risk_levels = []
        risk_colors = []
        for p in probabilities:
            lvl, col, _ = self._determine_risk_level(p)
            risk_levels.append(lvl)
            risk_colors.append(col)

        # Build enriched output
        batch_df["customerID"] = cust_ids
        batch_df["Predicted_Churn"] = predictions
        batch_df["Churn_Probability_Pct"] = prob_percentages
        batch_df["Risk_Level"] = risk_levels

        # Summary statistics
        total_records = len(batch_df)
        predicted_churn_count = sum(1 for p in predictions if p == "Likely to Churn")
        churn_rate = round((predicted_churn_count / total_records) * 100, 1) if total_records > 0 else 0
        
        monthly_col = pd.to_numeric(batch_df.get("MonthlyCharges", 0), errors="coerce").fillna(0)
        revenue_at_risk = round(float(monthly_col[batch_df["Predicted_Churn"] == "Likely to Churn"].sum()), 2)
        total_monthly_revenue = round(float(monthly_col.sum()), 2)

        risk_counts = {
            "Low": sum(1 for r in risk_levels if r == "Low"),
            "Medium": sum(1 for r in risk_levels if r == "Medium"),
            "High": sum(1 for r in risk_levels if r == "High"),
            "Critical": sum(1 for r in risk_levels if r == "Critical")
        }

        # Convert top rows to dict for preview
        preview_records = batch_df.head(100).to_dict(orient="records")

        return {
            "summary": {
                "total_records": total_records,
                "predicted_churn_count": predicted_churn_count,
                "predicted_retained_count": total_records - predicted_churn_count,
                "predicted_churn_rate": churn_rate,
                "total_monthly_revenue": total_monthly_revenue,
                "revenue_at_risk": revenue_at_risk,
                "risk_breakdown": risk_counts
            },
            "preview_records": preview_records,
            "full_df": batch_df
        }

    def simulate_scenario(self, original_data: dict, modified_data: dict) -> dict:
        """
        Calculates the delta between baseline customer data and a simulated retention scenario.
        """
        baseline_result = self.predict_single(original_data)
        simulated_result = self.predict_single(modified_data)

        prob_delta = round(simulated_result["churn_probability"] - baseline_result["churn_probability"], 1)
        
        # Calculate Estimated Lifetime Value Saved (MonthlyCharges * 12 mos)
        monthly = float(original_data.get("MonthlyCharges", 60.0))
        annual_val = round(monthly * 12.0, 2)
        
        return {
            "baseline": baseline_result,
            "simulated": simulated_result,
            "probability_delta": prob_delta,
            "risk_reduced": prob_delta < 0,
            "risk_level_transition": f"{baseline_result['risk_level']} → {simulated_result['risk_level']}",
            "annual_customer_value": annual_val
        }


# Singleton Predictor Instance
_predictor_instance = None

def get_predictor() -> ChurnPredictor:
    """Returns singleton predictor instance."""
    global _predictor_instance
    if _predictor_instance is None:
        _predictor_instance = ChurnPredictor()
    return _predictor_instance


if __name__ == "__main__":
    predictor = get_predictor()
    sample_customer = {
        "gender": "Male",
        "SeniorCitizen": 0,
        "Partner": "No",
        "Dependents": "No",
        "tenure": 2,
        "PhoneService": "Yes",
        "MultipleLines": "No",
        "InternetService": "Fiber optic",
        "OnlineSecurity": "No",
        "OnlineBackup": "No",
        "DeviceProtection": "No",
        "TechSupport": "No",
        "StreamingTV": "Yes",
        "StreamingMovies": "Yes",
        "Contract": "Month-to-month",
        "PaperlessBilling": "Yes",
        "PaymentMethod": "Electronic check",
        "MonthlyCharges": 95.50,
        "TotalCharges": 191.00
    }
    result = predictor.predict_single(sample_customer)
    print("Single Prediction Result:")
    print(f"Prediction: {result['churn_prediction']} ({result['churn_probability']}%) - Risk: {result['risk_level']}")
