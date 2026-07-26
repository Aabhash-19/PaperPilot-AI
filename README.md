# PaperPilot AI 🚀
### Explainable Grade-Change Intelligence for Paper Manufacturing

> **Predict deviations. Recommend safe actions. Stabilize faster.**

PaperPilot AI is a human-in-the-loop industrial decision-support copilot designed to forecast Basis Weight deviations during paper-machine grade transitions, identify responsible process variables, recommend safe corrective setpoints, explain every suggestion, and learn from operator feedback.

---

## 🌟 Key Capabilities
- **Off-Spec Risk Classifier**: Predicts probability of Basis Weight crossing $\pm 2.5\%$ quality limits within 120 seconds using LightGBM.
- **Future Trajectory Forecaster**: Direct multi-horizon forecasting of Basis Weight (GSM) over the next 180 seconds with 95% confidence bands.
- **Root-Cause Analysis (SHAP)**: Tree SHAP feature attributions explaining which process variables contribute to off-spec risk.
- **3-Layer Safe Recommendation Engine**:
  - *Layer 1*: Recipe & Safety Constraints (min/max bounds, max ramp rate).
  - *Layer 2*: Historical Operator Action Mining.
  - *Layer 3*: Counterfactual Multi-Objective Optimization.
- **Historical Process Memory**: K-Nearest Neighbors similarity retrieval pulling past successful & unsuccessful grade change analogues.
- **Human-in-the-Loop Feedback**: Accept, Reject, Modify, Already Done controls with audit logging.
- **Interactive Operator Dashboard**: Built with Next.js 14, TypeScript, Tailwind CSS, and Apache ECharts.

---

## 🛠️ Folder Structure

```
paperpilot-ai/
├── frontend/             # Next.js 14 TypeScript Operator Dashboard
│   ├── app/              # App router pages & layouts
│   ├── components/       # UI panels, controls & feedback modals
│   ├── charts/           # Industrial ECharts for trajectories & SHAP
│   ├── services/         # REST & WebSocket API clients
│   └── types/            # TypeScript data models & schemas
├── backend/              # FastAPI Application & ML Engine
│   ├── app/
│   │   ├── api/          # REST endpoints & WebSockets
│   │   ├── core/         # Config & safety rules engine
│   │   ├── database/     # SQLAlchemy models & DB sessions
│   │   ├── schemas/      # Pydantic request/response validation schemas
│   │   ├── services/     # Business logic & inference orchestrator
│   │   └── main.py       # Application launcher
│   ├── ml/
│   │   ├── preprocessing/# Signal cleaning, resampling, segmentation
│   │   ├── features/     # Lag, trend, rolling & interaction feature engineering
│   │   ├── training/     # Risk classifier & stabilization regressors
│   │   ├── forecasting/  # Multi-horizon Basis Weight forecaster
│   │   ├── explainability/# SHAP explainers & rule-based NL generator
│   │   ├── recommendations/# 3-layer constrained counterfactual optimizer
│   │   └── evaluation/   # Operational & technical evaluation metrics
│   └── tests/            # Pytest test suite for ML & API endpoints
├── simulator/            # Paper machine transition physics simulator
├── data/                 # Raw & cleaned datasets, recipes
├── models/               # Serialized model artifacts (.joblib / .json)
├── docker-compose.yml    # Container deployment manifest
└── architecture.md       # System architecture specification
```

---

## 🚀 Quick Start Instructions

### 1. Backend Setup & Startup
```bash
# Install Python dependencies
pip install -r requirements.txt # or pip install lightgbm xgboost shap fastapi uvicorn sqlalchemy pydantic optuna scikit-learn pandas numpy scipy python-multipart pytest

# Run backend tests
python3 -m pytest backend/tests/test_backend.py

# Start FastAPI backend server
python3 -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
```
Backend API will be live at `http://localhost:8000` with interactive Swagger docs at `http://localhost:8000/docs`.

### 2. Frontend Dashboard Setup & Startup
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:3000` in your web browser to access the PaperPilot AI Operator Dashboard.

---

## 🐳 Docker Deployment
```bash
docker-compose up --build
```
