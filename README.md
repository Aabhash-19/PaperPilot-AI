# PAPERPILOT AI
### Explainable Grade-Change Intelligence for Paper Manufacturing

> **Predict deviations. Recommend safe actions. Stabilize faster.**

🌐 **Live Production App**: [https://paper-pilot-ai-blush.vercel.app](https://paper-pilot-ai-blush.vercel.app)  
📁 **GitHub Repository**: [https://github.com/Aabhash-19/PaperPilot-AI](https://github.com/Aabhash-19/PaperPilot-AI)

---

## 1. Executive Summary

**PaperPilot AI** is a human-in-the-loop industrial decision-support copilot designed for paper-machine grade changes. Its primary objective is to forecast when Basis Weight is at risk of moving more than 2.5% away from its quality target, recommend safe corrective setpoints before quality limits are crossed, shorten stabilization time, and provide a clear, evidence-based rationale for every prediction.

> **Core Philosophy**: Instead of merely warning that the process may fail, PaperPilot AI explains **what** is likely to happen, **when** it may happen, **why** it is happening, **what** the operator should change, **how much improvement** is expected, and **which evidence** supports the recommendation.

---

## 2. Problem Statement

A paper machine produces diverse paper grades such as notebook paper, tissue, printing paper, and heavy packaging paper. Each grade requires a distinct combination of machine speed, stock flow (pulp delivery rate), filler flow, steam pressure (drying energy), and moisture targets.

When changing from one paper grade to another, process variables cannot move instantly to their new steady-state values due to physical actuator limits and thermal lag. During this transition window, the produced paper frequently becomes too heavy, too light, too wet, or too dry. This creates substantial material waste, slows production, and demands skilled operator intervention.

- **Basis Weight**: The mass of paper per unit area, expressed in GSM (grams per square metre).
- **Setpoint**: The target setting for a process variable (e.g., 80 GSM, 62.5 L/min stock flow).
- **Off-Spec**: Produced paper falling outside acceptable quality specification limits (±2.5% deviation).
- **Stabilization Time**: The duration required for the new paper grade to settle continuously inside quality limits.
- **Recipe**: The approved set of operating limits and target settings for a specific paper grade.

---

## 3. Proposed Solution & Capabilities

PaperPilot AI operates above existing QCS (Quality Control System) and DCS (Distributed Control System) automation layers as an intelligence and advisory copilot. It watches grade transitions, analyzes historical process patterns, and provides actionable, safety-constrained guidance to operators.

| Capability | What It Does | Example Output |
| :--- | :--- | :--- |
| **Risk Prediction** | Forecasts off-spec risk within a future time window (120s). | *82% risk of crossing lower limit in 90 seconds* |
| **Trajectory Forecasting** | Estimates Basis Weight trajectory over the next 180 seconds. | *Expected Basis Weight: 77.8 GSM at +90 seconds* |
| **Root-Cause Analysis** | Ranks the variables contributing most to predicted risk using Tree SHAP. | *Stock-flow ramp lag is the dominant cause (+0.35 SHAP)* |
| **Safe Recommendation** | Suggests setpoint changes obeying recipe and equipment limits. | *Increase stock flow setpoint by 2.1%; hold speed for 60s* |
| **Impact Estimation** | Estimates risk and stabilization time improvements before/after action. | *Risk drops from 82% → 21%; stabilization improves by 2.3 min* |
| **Historical Memory** | Retrieves top similar successful historical transitions as evidence. | *Recipe limits + 31 similar successful historical transitions* |
| **Operator Feedback** | Records Accept, Reject, or Modify decisions into an audit log. | *Recommendation accepted; stock flow setpoint updated* |

---

## 4. Why PaperPilot AI Is Strong

- **Predictive**: Warns up to 120 seconds *before* quality limits are violated.
- **Prescriptive**: Recommends exact, actionable setpoint movements.
- **Explainable**: Every alert includes root causes, evidence, and confidence scores.
- **Safety-Constrained**: Enforces hard recipe bounds; no suggestion violates equipment or safety limits.
- **Historical Memory**: Leverages past successful and failed grade changes as empirical evidence.
- **Human-Centered (Advisory Mode)**: Operators retain full control to accept, reject, or modify AI suggestions.
- **Measurable**: Tracks post-action stabilization time and risk reduction in real time.

---

## 5. System Architecture & Workflow

```
       +-------------------------------------------------------+
       |             Human Machine Interface (HMI)             |
       |         Next.js 14+ Operator Advisory Dashboard       |
       +---------------------------+---------------------------+
                                   ^
                                   | REST APIs / WebSockets
                                   v
       +-------------------------------------------------------+
       |                PaperPilot AI Backend                  |
       |             FastAPI Service Orchestrator              |
       +-------+-------------------+-------------------+-------+
               |                   |                   |
               v                   v                   v
      +-----------------+ +-----------------+ +-----------------+
      |  LightGBM Risk  | |   Multi-Horizon | |   3-Layer Safe  |
      |   Classifier    | |   Forecaster    | |  Recommendation |
      +-----------------+ +-----------------+ +-----------------+
               |                   |                   |
               +-------------------+-------------------+
                                   |
                                   v
       +-------------------------------------------------------+
       |             Tree SHAP & Evidence Generator            |
       +---------------------------+---------------------------+
                                   ^
                                   | Telemetry & Feedback
                                   v
       +-------------------------------------------------------+
       |              Paper Machine Physics Engine             |
       |      Multivariable Process Sensors & Actuators        |
       +-------------------------------------------------------+
```

---

## 6. Machine Learning Pipeline

1. **Off-Spec Risk Classifier (`risk_classifier.py`)**:
   - **Model**: LightGBM Classifier.
   - **Target**: `1` if Basis Weight crosses $\pm 2.5\%$ spec limit within 120 seconds; `0` otherwise.
   - **Validation Rule**: Whole-transition splits (`GroupKFold`) to eliminate data leakage across consecutive rows.
2. **Basis Weight Trajectory Forecaster (`trajectory_forecaster.py`)**:
   - **Model**: Direct Multi-Horizon LightGBM Regressors.
   - **Output**: Forecasts Basis Weight over 180 seconds with expanding 95% confidence bands.
3. **Stabilization-Time Predictor (`stabilization_predictor.py`)**:
   - **Model**: LightGBM Regressor estimating remaining seconds until steady-state.
4. **Similar Transition Retrieval (`similarity.py`)**:
   - **Model**: K-Nearest Neighbors on standardized transition feature vectors (grade pair, initial condition, recipe delta, early ramp dynamics) retrieving top analogues.

---

## 7. 3-Layer Safety Recommendation Engine

```
 [ Current Telemetry & Predictions ]
                 │
                 ▼
  ┌──────────────────────────────┐
  │ Layer 1: Recipe Safety Rules │  ──► Rejects forbidden/out-of-bound candidates
  └──────────────┬───────────────┘
                 │
                 ▼
  ┌──────────────────────────────┐
  │ Layer 2: Operator Action Log │  ──► Extracts winning setpoint adjustments
  └──────────────┬───────────────┘
                 │
                 ▼
  ┌──────────────────────────────┐
  │ Layer 3: Counterfactual Opt  │  ──► Minimizes Total Cost:
  └──────────────┬───────────────┘      Cost = Risk + 0.3*StabTime + 0.1*ActionSize
                 │
                 ▼
     [ Safe Prescriptive Action ]
```

---

## 8. Explainability & 6 Grounded Questions

PaperPilot AI provides grounded answers without ungrounded LLM hallucinations:

1. **What may happen?** *"Basis Weight (77.8 GSM) is at risk of falling below lower specification limit (78.0 GSM)."*
2. **When?** *"Within approximately 75 to 120 seconds."*
3. **Why?** *"Stock Flow to Speed Ratio is lagging behind target transition curve."*
4. **What should change?** *"Set Stock Flow setpoint to 62.5 L/min; Hold Machine Speed steady for 60s."*
5. **What evidence supports it?** *"Tree SHAP attribution + Recipe limits + 31 similar successful historical transitions."*
6. **How confident is the system?** *"Prediction confidence: 88% | Recommendation confidence: 91%"*

---

## 9. Technology Stack

- **Frontend**: Next.js 14 (App Router, TypeScript), Tailwind CSS, Lucide Icons, Apache ECharts.
- **Backend**: Python 3.13, FastAPI, Pydantic v2, SQLAlchemy ORM, SQLite / PostgreSQL.
- **Machine Learning**: LightGBM, XGBoost, SHAP, Scikit-Learn, Optuna, Pandas, NumPy, SciPy.
- **Real-Time Stream**: FastAPI WebSockets & Python paper-machine physics simulator.
- **Hosting & Deployment**: Vercel (Frontend), Render (Backend), Docker & Docker Compose.

---

## 10. Folder Structure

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
├── requirements.txt      # Python dependencies
└── README.md             # Project documentation
```

---

## 11. Local Running & Development

### 1. Run Backend (FastAPI Engine)
```bash
python3 -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
```
Backend API will be live at `http://localhost:8000` with Swagger docs at `http://localhost:8000/docs`.

### 2. Run Frontend (Next.js Dashboard)
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:3000` to view the operator dashboard.

### 3. Run Backend Test Suite
```bash
python3 -m pytest backend/tests/test_backend.py
```

### 4. Single Command Docker Deployment
```bash
docker-compose up --build
```
