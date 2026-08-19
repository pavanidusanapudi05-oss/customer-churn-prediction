import os
import io
import json
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    send_file,
    Response
)

import config
from src.model_trainer import ensure_models_loaded
from src.insights import load_eda_summary
from src.predictor import get_predictor

# Ensure ML models and assets are initialized before accepting requests
ensure_models_loaded()

app = Flask(__name__)
app.config["SECRET_KEY"] = config.SECRET_KEY
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB max upload size

# Preload Predictor
predictor = get_predictor()


# ---------------------------------------------------------
# Web Page Routes
# ---------------------------------------------------------

@app.route("/")
def dashboard():
    """Renders Executive Overview Dashboard."""
    eda = load_eda_summary()
    with open(config.METRICS_PATH, "r") as f:
        metrics_data = json.load(f)
    return render_template("dashboard.html", active_page="dashboard", eda=eda, metrics=metrics_data)


@app.route("/predict")
def predict_page():
    """Renders Single Customer Churn Prediction Page."""
    return render_template("predict.html", active_page="predict")


@app.route("/batch")
def batch_page():
    """Renders Batch CSV Upload and Prediction Page."""
    return render_template("batch.html", active_page="batch")


@app.route("/simulator")
def simulator_page():
    """Renders Interactive What-If Retention Scenario Simulator."""
    return render_template("simulator.html", active_page="simulator")


@app.route("/models")
def models_page():
    """Renders ML Model Benchmark & Comparison Center."""
    with open(config.METRICS_PATH, "r") as f:
        metrics_data = json.load(f)
    with open(config.FEATURE_IMPORTANCE_PATH, "r") as f:
        feature_importance = json.load(f)
    return render_template(
        "models.html",
        active_page="models",
        metrics=metrics_data,
        feature_importance=feature_importance
    )


@app.route("/api-docs")
def api_docs_page():
    """Renders REST API Documentation & Playground."""
    return render_template("api_docs.html", active_page="api_docs")


# ---------------------------------------------------------
# REST API Endpoints
# ---------------------------------------------------------

@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint for deployment monitoring."""
    return jsonify({
        "status": "healthy",
        "service": "Customer Churn Prediction System",
        "version": "1.0.0",
        "model_loaded": predictor._model is not None or predictor._full_pipeline is not None,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }), 200


@app.route("/api/predict", methods=["POST"])
def api_predict():
    """
    Predict churn for a single customer payload.
    """
    try:
        data = request.get_json(force=True)
        if not data:
            return jsonify({"error": "No input payload provided"}), 400

        # Validate required numerical inputs
        required_numeric = ["tenure", "MonthlyCharges"]
        for field in required_numeric:
            if field not in data or data[field] is None:
                return jsonify({"error": f"Missing required field: {field}"}), 400
            try:
                data[field] = float(data[field])
            except ValueError:
                return jsonify({"error": f"Field '{field}' must be a valid number"}), 400

        # Parse TotalCharges if not provided
        if "TotalCharges" not in data or data["TotalCharges"] is None or str(data["TotalCharges"]).strip() == "":
            data["TotalCharges"] = round(data["MonthlyCharges"] * max(1, data["tenure"]), 2)
        else:
            try:
                data["TotalCharges"] = float(data["TotalCharges"])
            except ValueError:
                data["TotalCharges"] = round(data["MonthlyCharges"] * max(1, data["tenure"]), 2)

        data["SeniorCitizen"] = int(data.get("SeniorCitizen", 0))

        result = predictor.predict_single(data)
        return jsonify({"success": True, "data": result}), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/batch-predict", methods=["POST"])
def api_batch_predict():
    """
    Batch prediction endpoint accepting CSV file or JSON list of records.
    """
    try:
        if "file" in request.files:
            file = request.files["file"]
            if file.filename == "":
                return jsonify({"error": "No file selected"}), 400
            if not file.filename.endswith(".csv"):
                return jsonify({"error": "Only CSV files are supported"}), 400

            df = pd.read_csv(file)
        elif request.is_json:
            json_data = request.get_json()
            if isinstance(json_data, list):
                df = pd.DataFrame(json_data)
            elif isinstance(json_data, dict) and "customers" in json_data:
                df = pd.DataFrame(json_data["customers"])
            else:
                return jsonify({"error": "Invalid JSON format. Expected list of records."}), 400
        else:
            return jsonify({"error": "No CSV file or JSON payload provided"}), 400

        if df.empty:
            return jsonify({"error": "The uploaded dataset is empty"}), 400

        batch_result = predictor.predict_batch(df)

        # Store dataframe in temporary session or prepare downloadable CSV string
        enriched_csv = batch_result["full_df"].to_csv(index=False)
        
        return jsonify({
            "success": True,
            "summary": batch_result["summary"],
            "preview_records": batch_result["preview_records"],
            "csv_content": enriched_csv
        }), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/simulate", methods=["POST"])
def api_simulate():
    """
    Simulates What-If retention impact between baseline and modified customer profiles.
    """
    try:
        payload = request.get_json(force=True)
        if not payload or "baseline" not in payload or "modified" not in payload:
            return jsonify({"error": "Payload must contain 'baseline' and 'modified' objects."}), 400

        result = predictor.simulate_scenario(payload["baseline"], payload["modified"])
        return jsonify({"success": True, "data": result}), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/metrics", methods=["GET"])
def api_metrics():
    """Returns trained models' comparison metrics."""
    try:
        with open(config.METRICS_PATH, "r") as f:
            metrics_data = json.load(f)
        with open(config.FEATURE_IMPORTANCE_PATH, "r") as f:
            feature_importance = json.load(f)
        return jsonify({
            "success": True,
            "metrics": metrics_data,
            "feature_importance": feature_importance
        }), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/insights", methods=["GET"])
def api_insights():
    """Returns dataset EDA summary and chart statistics."""
    try:
        eda = load_eda_summary()
        return jsonify({"success": True, "data": eda}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/sample-csv", methods=["GET"])
def api_sample_csv():
    """Serves sample batch CSV for testing."""
    try:
        if not config.SAMPLE_BATCH_PATH.exists():
            from src.data_loader import create_sample_batch_csv
            create_sample_batch_csv()

        return send_file(
            config.SAMPLE_BATCH_PATH,
            mimetype="text/csv",
            as_attachment=True,
            download_name="sample_customers_batch.csv"
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------------
# Production Entry Point
# ---------------------------------------------------------

if __name__ == "__main__":
    print(f"Starting Customer Churn Prediction Server on {config.HOST}:{config.PORT}")
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
