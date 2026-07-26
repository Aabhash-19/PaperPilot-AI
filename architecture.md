# PaperPilot AI: System Architecture Specification

## 1. System Overview
PaperPilot AI is a human-in-the-loop industrial decision-support system sitting above existing Quality Control System (QCS) and Distributed Control System (DCS) layers in paper manufacturing mills.

```
       +-------------------------------------------------------+
       |             Human Machine Interface (HMI)             |
       |       Next.js 14+ Operator Advisory Dashboard        |
       +---------------------------+---------------------------+
                                   ^
                                   | REST / WebSockets
                                   v
       +-------------------------------------------------------+
       |                PaperPilot AI Engine                   |
       |           FastAPI Service Orchestrator                |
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
                                   | Process Telemetry & Feedback
                                   v
       +-------------------------------------------------------+
       |               QCS / DCS Automation Layer               |
       |         Paper Machine Actuators & Sensors            |
       +-------------------------------------------------------+
```

## 2. Machine Learning Architecture
- **Off-Spec Risk Classifier**: LightGBM Classifier trained with transition-level splits (`GroupKFold`) predicting probability of crossing $\pm 2.5\%$ Basis Weight quality limits within 120 seconds.
- **Basis Weight Trajectory Forecaster**: Direct multi-horizon LightGBM Regressors forecasting Basis Weight (GSM) over 180 seconds with expanding 95% confidence bands.
- **Stabilization-Time Predictor**: LightGBM Regressor estimating seconds until continuous steady-state.
- **Historical Process Memory**: K-Nearest Neighbors on standardized feature representations (grade pair, initial condition, recipe delta, early ramp dynamics) retrieving analogues.

## 3. Recommendation & Safety Constraints
- **Layer 1**: Enforces hard recipe bounds, maximum actuator ramp rates per minute, equipment limits, and sensor health checks.
- **Layer 2**: Studies winning setpoint adjustments from historical analogues.
- **Layer 3**: Counterfactual optimization seeking setpoints minimizing:
  $$\text{Total Cost} = \text{Risk} + 0.3 \cdot \text{Stabilization Time} + 0.1 \cdot \text{Action Size}$$

## 4. Explainability & Grounding
- Uses Tree SHAP values to quantify feature attributions.
- Answers 6 core operator questions using deterministic, grounded rule-based text generation (zero ungrounded LLM hallucinations).
