# 🚀 ChurnIQ: Customer Churn Prediction & Retention Intelligence System

A complete, production-ready **Machine Learning Web Application and REST API** that analyzes customer demographic, service usage, contract terms, and billing information to predict customer churn probability, assign granular risk tiers, and generate tailored, actionable retention interventions.

---

## 🌟 Key Highlights & Capabilities

- **📊 Executive Analytics Dashboard**: Real-time KPI cards (Total Customers, Overall Churn Rate, Active Base, ARPU, Monthly Revenue at Risk) with interactive Chart.js visualizations by Contract Type, Tenure Cohorts, Payment Methods, and Internet Services.
- **🔮 Single Customer Churn Predictor**: Granular prediction form with 1-click presets (*High-Risk Newbie*, *Medium-Risk Senior*, *Loyal Long-Term*), interactive probability meter, risk level badges (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`), positive/protective factor attributions, and strategic retention recommendations.
- **📁 High-Throughput Batch Scoring & Export**: Drag-and-drop CSV batch upload, real-time risk assessment, searchable preview table, sample CSV template generator, and 1-click download of enriched datasets with predicted churn and risk tiers.
- **💡 Interactive What-If Retention Simulator**: Real-time commercial and support scenario simulator showing the immediate reduction in churn probability, risk level transitions, and preserved annual Customer Lifetime Value ($ LTV).
- **🔬 Multi-Model Benchmark & Evaluation Center**: Standardized evaluation and comparison of 5 classification models (**Logistic Regression**, **Gradient Boosting**, **Random Forest**, **Extra Trees**, and **AdaBoost**) with comparative metrics (Accuracy, ROC-AUC, Precision, Recall, F1-Score), multi-model interactive ROC curves, and confusion matrix heatmaps.
- **📑 Developer REST API Gateway & Interactive Playground**: Comprehensive REST API endpoints (`/api/predict`, `/api/batch-predict`, `/api/simulate`, `/api/metrics`, `/api/insights`, `/health`) with built-in live testing sandbox.
- **🛡️ 100% Deployment-Ready Architecture**: Self-bootstrapping ML assets on startup, zero hardcoded local filepaths, Docker containerization, Procfile, Render blueprint, pinned dependencies, and automated test suite.

---

## 🏗️ Architecture & Project Structure

```
ML PROJECT/
├── app.py                      # Production Flask application & REST API endpoints
├── config.py                   # Centralized configuration, risk thresholds & path management
├── requirements.txt            # Pinned, cross-platform production dependencies
├── Dockerfile                  # Containerized deployment specification
├── Procfile                    # Web process configuration for Render/Heroku/Railway
├── render.yaml                 # 1-Click Render blueprint deployment specification
├── .gitignore                  # Git ignore rules for virtual environments and caches
├── README.md                   # Comprehensive project documentation
├── data/
│   ├── raw/
│   │   └── telco_customer_churn.csv  # 7,043 record Telco Customer Churn dataset
│   └── sample_batch_predict.csv      # Sample batch CSV template for testing uploads
├── src/
│   ├── __init__.py
│   ├── data_loader.py          # Data ingestion, schema validation & synthetic data generator
│   ├── preprocessor.py         # Custom transformers, feature engineering & column transformers
│   ├── model_trainer.py        # Multi-model training, benchmarking & champion selection
│   ├── predictor.py            # Single & batch inference, risk driver attribution & retention rules
│   └── insights.py             # Precalculated statistical analytics & KPI aggregator
├── models/
│   ├── best_model.joblib       # Champion trained classification model
│   ├── preprocessor.joblib     # Serialized preprocessing pipeline
│   ├── full_pipeline.joblib    # End-to-end inference pipeline
│   ├── model_metrics.json      # Benchmark metrics & ROC curve points
│   ├── eda_summary.json        # Precomputed dataset exploratory analytics
│   └── feature_importance.json # Model global feature weights
├── static/
│   ├── css/
│   │   └── custom.css          # Glassmorphism dark-theme styling & animations
│   └── js/
│       ├── dashboard.js        # Executive analytics charts renderer
│       ├── predict.js          # Single customer calculator & preset handler
│       ├── batch.js            # Batch CSV upload, table search & CSV export
│       ├── simulator.js        # What-If retention scenario simulator
│       └── models.js           # Multi-model ROC curves & feature importances
├── templates/
│   ├── base.html               # Base layout with sidebar & status indicators
│   ├── dashboard.html          # Executive analytics dashboard
│   ├── predict.html            # Single customer predictor & retention advice
│   ├── batch.html              # Batch CSV scoring & export suite
│   ├── simulator.html          # What-If scenario retention simulator
│   ├── models.html             # Model benchmark & evaluation center
│   └── api_docs.html           # Developer REST API documentation & playground
└── tests/
    ├── __init__.py
    ├── test_pipeline.py        # Pipeline, transformer & inference unit tests
    └── test_api.py             # Flask endpoints & web routes integration tests
```

---

## 🔬 Machine Learning Pipeline & Methodology

### 1. Data Cleaning & Feature Engineering
- **Missing Value Imputation**: Automatically infers missing or zero `TotalCharges` using customer tenure and monthly charges.
- **Tenure Grouping**: Categorizes customer tenure into lifecycle cohorts: `0-12m`, `13-24m`, `25-48m`, `49-72m`.
- **Total Services Count**: Aggregates active product subscriptions across Phone, Internet, Security, Backup, Device Protection, Tech Support, and Streaming.
- **Support & Security Index**: Flags customers with critical retention-driving support services.
- **Short-Term Contract Indicator**: Flags high-volatility month-to-month contracts.
- **Charge Ratio**: Evaluates price burden relative to cumulative lifetime spend.

### 2. Multi-Model Benchmark Comparison (Stratified 80/20 Split)

| Algorithm | ROC-AUC | Accuracy | Precision | Recall | F1-Score | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Logistic Regression** | **89.15%** | **80.84%** | **80.09%** | **80.44%** | **80.09%** | 🏆 **Champion** |
| **Gradient Boosting** | 88.60% | 81.26% | 80.42% | 80.30% | 80.42% | Candidate |
| **AdaBoost Classifier** | 88.39% | 80.48% | 80.31% | 83.11% | 80.31% | Candidate |
| **Random Forest** | 88.23% | 80.70% | 79.97% | 80.44% | 79.97% | Candidate |
| **Extra Trees** | 87.75% | 79.70% | 78.94% | 79.41% | 78.94% | Candidate |

### 3. Risk Tier Taxonomy

| Risk Tier | Probability Range | Badge Color | Recommended Business Action |
| :--- | :---: | :---: | :--- |
| **Low** | `0.0% - 24.9%` | 🟢 Green | Maintain baseline engagement; offer referral loyalty rewards. |
| **Medium** | `25.0% - 49.9%` | 🟡 Amber | Proactive quarterly check-in; explore annual contract upgrades. |
| **High** | `50.0% - 74.9%` | 🟠 Orange | Urgent retention offer; discount annual contract conversion. |
| **Critical** | `75.0% - 100.0%` | 🔴 Rose/Red | Immediate specialist intervention; 15-20% plan discount + support pack. |

---

## 💻 Local Quickstart

### Prerequisites
- Python 3.9, 3.10, 3.11, or 3.12+
- Git

### 1. Clone & Set Up Environment
```bash
# Clone the repository
git clone <repository-url>
cd "ML PROJECT"

# Create a virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Train Models & Bootstrap Data (Automatic on first run)
```bash
python -m src.data_loader
python -m src.model_trainer
```

### 3. Run Automated Tests
```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

### 4. Launch the Web Application
```bash
python app.py
```
Open your browser and navigate to `http://localhost:5000`.

---

## 🐳 Docker Deployment

To build and run the application container locally or on any cloud container service:

```bash
# 1. Build the Docker image
docker build -t churniq-app .

# 2. Run container on port 5000
docker run -d -p 5000:5000 --name churn-prediction churniq-app

# 3. Test container health
curl http://localhost:5000/health
```

---

## ☁️ Cloud Deployment Options

### Deploy to Render (Recommended - 1-Click)
1. Fork or push this repository to GitHub.
2. Log in to [Render](https://render.com) and click **New → Web Service**.
3. Connect your repository. Render will automatically detect `render.yaml` or use:
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt && python -m src.data_loader && python -m src.model_trainer`
   - **Start Command**: `gunicorn --bind 0.0.0.0:$PORT --workers 2 --threads 2 --timeout 120 app:app`
   - **Health Check Path**: `/health`

### Deploy to Railway / Heroku
The included `Procfile` is preconfigured:
```
web: gunicorn --bind 0.0.0.0:$PORT --workers 2 --threads 2 --timeout 120 app:app
```

---

## 🔌 Programmatic REST API Reference

### 1. Health Check
`GET /health`
```json
{
  "status": "healthy",
  "service": "Customer Churn Prediction System",
  "version": "1.0.0",
  "model_loaded": true,
  "timestamp": "2026-08-19T12:57:09Z"
}
```

### 2. Predict Customer Churn
`POST /api/predict`
```bash
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{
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
    "MonthlyCharges": 94.80,
    "TotalCharges": 189.60
  }'
```

### 3. Batch Scoring
`POST /api/batch-predict`
```bash
curl -X POST http://localhost:5000/api/batch-predict \
  -F "file=@customers.csv"
```

### 4. What-If Simulation
`POST /api/simulate`
```json
{
  "baseline": { ... },
  "modified": { ... }
}
```

---

## 🛡️ License & Acknowledgements

Developed as an enterprise-grade Machine Learning & Retention Intelligence solution using the IBM Telco Customer Churn reference architecture.
Licensed under the **MIT License**.
