import unittest
import json
import io
import pandas as pd

from app import app
import config


class TestAPI(unittest.TestCase):
    
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_health_endpoint(self):
        """Test /health endpoint returns 200 and healthy status."""
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["status"], "healthy")
        self.assertTrue(data["model_loaded"])

    def test_page_routes(self):
        """Test all frontend page routes return HTTP 200."""
        routes = ["/", "/predict", "/batch", "/simulator", "/models", "/api-docs"]
        for route in routes:
            with self.subTest(route=route):
                response = self.client.get(route)
                self.assertEqual(response.status_code, 200)

    def test_api_predict_valid(self):
        """Test POST /api/predict with valid payload."""
        payload = {
            "gender": "Male",
            "SeniorCitizen": 0,
            "Partner": "Yes",
            "Dependents": "No",
            "tenure": 12,
            "PhoneService": "Yes",
            "MultipleLines": "No",
            "InternetService": "DSL",
            "OnlineSecurity": "Yes",
            "OnlineBackup": "No",
            "DeviceProtection": "No",
            "TechSupport": "Yes",
            "StreamingTV": "No",
            "StreamingMovies": "No",
            "Contract": "One year",
            "PaperlessBilling": "No",
            "PaymentMethod": "Bank transfer (automatic)",
            "MonthlyCharges": 55.00,
            "TotalCharges": 660.00
        }
        response = self.client.post(
            "/api/predict",
            data=json.dumps(payload),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertIn("churn_probability", data["data"])
        self.assertIn("risk_level", data["data"])

    def test_api_predict_invalid_missing_fields(self):
        """Test POST /api/predict returns 400 when critical fields are missing."""
        invalid_payload = {
            "gender": "Male"
            # Missing tenure and MonthlyCharges
        }
        response = self.client.post(
            "/api/predict",
            data=json.dumps(invalid_payload),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn("error", data)

    def test_api_batch_predict_json(self):
        """Test POST /api/batch-predict with JSON array."""
        records = [
            {
                "customerID": f"TEST-{i}",
                "gender": "Female",
                "SeniorCitizen": 0,
                "Partner": "No",
                "Dependents": "No",
                "tenure": 5 + i,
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
                "MonthlyCharges": 80.0 + i,
                "TotalCharges": (80.0 + i) * (5 + i)
            }
            for i in range(5)
        ]
        response = self.client.post(
            "/api/batch-predict",
            data=json.dumps(records),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["summary"]["total_records"], 5)
        self.assertEqual(len(data["preview_records"]), 5)

    def test_api_batch_predict_csv_upload(self):
        """Test POST /api/batch-predict with multipart CSV file upload."""
        csv_data = "customerID,gender,SeniorCitizen,Partner,Dependents,tenure,PhoneService,MultipleLines,InternetService,OnlineSecurity,OnlineBackup,DeviceProtection,TechSupport,StreamingTV,StreamingMovies,Contract,PaperlessBilling,PaymentMethod,MonthlyCharges,TotalCharges\nCUST-1,Male,0,No,No,4,Yes,No,Fiber optic,No,No,No,No,Yes,Yes,Month-to-month,Yes,Electronic check,85.50,342.00\n"
        data = {
            "file": (io.BytesIO(csv_data.encode("utf-8")), "test_customers.csv")
        }
        response = self.client.post(
            "/api/batch-predict",
            data=data,
            content_type="multipart/form-data"
        )
        self.assertEqual(response.status_code, 200)
        res_json = response.get_json()
        self.assertTrue(res_json["success"])
        self.assertEqual(res_json["summary"]["total_records"], 1)

    def test_api_simulate(self):
        """Test POST /api/simulate endpoint."""
        payload = {
            "baseline": {
                "gender": "Female",
                "SeniorCitizen": 0,
                "tenure": 2,
                "Contract": "Month-to-month",
                "MonthlyCharges": 90.0,
                "TotalCharges": 180.0,
                "TechSupport": "No",
                "OnlineSecurity": "No",
                "PaymentMethod": "Electronic check"
            },
            "modified": {
                "gender": "Female",
                "SeniorCitizen": 0,
                "tenure": 2,
                "Contract": "Two year",
                "MonthlyCharges": 80.0,
                "TotalCharges": 160.0,
                "TechSupport": "Yes",
                "OnlineSecurity": "Yes",
                "PaymentMethod": "Bank transfer (automatic)"
            }
        }
        response = self.client.post(
            "/api/simulate",
            data=json.dumps(payload),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertIn("probability_delta", data["data"])

    def test_api_metrics(self):
        """Test GET /api/metrics endpoint."""
        response = self.client.get("/api/metrics")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertIn("best_model_name", data["metrics"])

    def test_api_insights(self):
        """Test GET /api/insights endpoint."""
        response = self.client.get("/api/insights")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertIn("kpis", data["data"])

    def test_api_sample_csv_download(self):
        """Test GET /api/sample-csv endpoint."""
        response = self.client.get("/api/sample-csv")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers.get("Content-Type"), "text/csv; charset=utf-8")


if __name__ == "__main__":
    unittest.main()
