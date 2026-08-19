import unittest
import pandas as pd
import numpy as np
from pathlib import Path

import config
from src.data_loader import load_dataset, generate_realistic_telco_data
from src.preprocessor import build_preprocessing_pipeline, ChurnFeatureEngineer
from src.predictor import get_predictor


class TestPipeline(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        cls.predictor = get_predictor()

    def test_data_generation_and_loading(self):
        """Test that data loader produces expected shape and required columns."""
        df = generate_realistic_telco_data(num_samples=100)
        self.assertEqual(len(df), 100)
        self.assertIn("Churn", df.columns)
        self.assertIn("MonthlyCharges", df.columns)
        self.assertIn("tenure", df.columns)
        self.assertIn("Contract", df.columns)

    def test_feature_engineering_transformer(self):
        """Test custom feature engineer transformer logic."""
        fe = ChurnFeatureEngineer()
        sample_df = pd.DataFrame([{
            "gender": "Male",
            "SeniorCitizen": 0,
            "tenure": 5,
            "MonthlyCharges": 70.0,
            "TotalCharges": 350.0,
            "PhoneService": "Yes",
            "MultipleLines": "Yes",
            "InternetService": "Fiber optic",
            "OnlineSecurity": "Yes",
            "TechSupport": "No",
            "Contract": "Month-to-month"
        }])
        
        transformed = fe.transform(sample_df)
        self.assertIn("TenureGroup", transformed.columns)
        self.assertEqual(transformed["TenureGroup"].iloc[0], "0-12m")
        self.assertIn("TotalServicesCount", transformed.columns)
        self.assertGreater(transformed["TotalServicesCount"].iloc[0], 0)
        self.assertIn("HasSupportServices", transformed.columns)
        self.assertEqual(transformed["HasSupportServices"].iloc[0], 1)
        self.assertIn("IsMonthToMonth", transformed.columns)
        self.assertEqual(transformed["IsMonthToMonth"].iloc[0], 1)

    def test_single_prediction_engine(self):
        """Test single customer inference output format and probability bounds."""
        customer = {
            "gender": "Female",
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
            "MonthlyCharges": 95.00,
            "TotalCharges": 190.00
        }

        result = self.predictor.predict_single(customer)
        self.assertIn("churn_prediction", result)
        self.assertIn("churn_probability", result)
        self.assertIn("risk_level", result)
        self.assertIn("risk_factors", result)
        self.assertIn("retention_recommendations", result)

        self.assertGreaterEqual(result["churn_probability"], 0.0)
        self.assertLessEqual(result["churn_probability"], 100.0)
        self.assertIn(result["risk_level"], ["Low", "Medium", "High", "Critical"])

    def test_batch_prediction_engine(self):
        """Test high-throughput batch scoring."""
        batch_df = generate_realistic_telco_data(num_samples=25).drop(columns=["Churn"])
        batch_result = self.predictor.predict_batch(batch_df)

        self.assertIn("summary", batch_result)
        self.assertEqual(batch_result["summary"]["total_records"], 25)
        self.assertIn("preview_records", batch_result)
        self.assertIn("Predicted_Churn", batch_result["full_df"].columns)
        self.assertIn("Risk_Level", batch_result["full_df"].columns)

    def test_what_if_simulator_delta(self):
        """Test What-If scenario calculation and risk delta."""
        base_customer = {
            "gender": "Male",
            "SeniorCitizen": 0,
            "Partner": "No",
            "Dependents": "No",
            "tenure": 3,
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
            "MonthlyCharges": 90.00,
            "TotalCharges": 270.00
        }

        # Intervention: 2-year contract + Tech Support + Bank Transfer
        modified_customer = dict(base_customer)
        modified_customer["Contract"] = "Two year"
        modified_customer["TechSupport"] = "Yes"
        modified_customer["OnlineSecurity"] = "Yes"
        modified_customer["PaymentMethod"] = "Bank transfer (automatic)"

        sim_result = self.predictor.simulate_scenario(base_customer, modified_customer)
        self.assertIn("baseline", sim_result)
        self.assertIn("simulated", sim_result)
        self.assertIn("probability_delta", sim_result)
        # Risk should decrease with 2-year contract and security services
        self.assertLess(sim_result["simulated"]["churn_probability"], sim_result["baseline"]["churn_probability"])
        self.assertTrue(sim_result["risk_reduced"])


if __name__ == "__main__":
    unittest.main()
