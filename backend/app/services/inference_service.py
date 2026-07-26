import pandas as pd
import numpy as np
import os
import json
from typing import Dict, List, Any, Optional

from simulator.paper_machine import PaperMachineSimulator, DEFAULT_RECIPES
from backend.ml.preprocessing.cleaner import DataCleaner
from backend.ml.preprocessing.segmenter import GradeTransitionSegmenter
from backend.ml.features.feature_builder import FeatureBuilder
from backend.ml.training.risk_classifier import OffSpecRiskClassifier
from backend.ml.forecasting.trajectory_forecaster import BasisWeightTrajectoryForecaster
from backend.ml.training.stabilization_predictor import StabilizationTimePredictor
from backend.ml.recommendations.similarity import SimilarTransitionRetriever
from backend.ml.recommendations.recommendation_engine import RecommendationEngine
from backend.ml.explainability.explainer import ModelExplainer

class InferenceService:
    """
    Central Inference Orchestrator & Live State Engine for PaperPilot AI.
    Loads and trains models, manages live paper-machine simulator state,
    and serves real-time prediction, forecasting, explainability, and recommendations.
    """
    def __init__(self):
        self.cleaner = DataCleaner()
        self.segmenter = GradeTransitionSegmenter()
        self.feature_builder = FeatureBuilder()
        
        self.risk_classifier = OffSpecRiskClassifier(horizon_seconds=120)
        self.trajectory_forecaster = BasisWeightTrajectoryForecaster()
        self.stabilization_predictor = StabilizationTimePredictor()
        self.similarity_retriever = SimilarTransitionRetriever(top_k=5)
        self.recommendation_engine = RecommendationEngine(DEFAULT_RECIPES)
        self.explainer = ModelExplainer()
        
        self.simulator = PaperMachineSimulator()
        self.recent_history_buffer: List[Dict[str, Any]] = []
        self.is_initialized = False

    def initialize_system(self, data_dir: str = "data"):
        """
        Loads or generates historical data and trains all ML models.
        """
        hist_trans_path = os.path.join(data_dir, "historical_transitions.csv")
        hist_read_path = os.path.join(data_dir, "sensor_readings.csv")
        
        if not os.path.exists(hist_trans_path) or not os.path.exists(hist_read_path):
            print("Generating new synthetic transition dataset...")
            df_trans, df_reads = self.simulator.generate_transition_dataset(num_transitions=40)
            os.makedirs(data_dir, exist_ok=True)
            df_trans.to_csv(hist_trans_path, index=False)
            df_reads.to_csv(hist_read_path, index=False)
        else:
            df_trans = pd.read_csv(hist_trans_path)
            df_reads = pd.read_csv(hist_read_path)

        # 1. Clean & Segment
        df_reads_cleaned, _ = self.cleaner.clean_sensor_data(df_reads)
        df_trans_segmented = self.segmenter.segment_transitions(df_reads_cleaned, df_trans)
        
        # 2. Train Risk Classifier
        print("Training Off-Spec Risk Classifier...")
        risk_metrics = self.risk_classifier.train(df_reads_cleaned)
        
        # 3. Train Trajectory Forecaster
        print("Training Basis Weight Trajectory Forecaster...")
        forecaster_metrics = self.trajectory_forecaster.train(df_reads_cleaned)
        
        # 4. Train Stabilization Predictor
        print("Training Stabilization-Time Predictor...")
        stab_metrics = self.stabilization_predictor.train(df_reads_cleaned, df_trans_segmented)
        
        # 5. Build Similarity Index
        print("Indexing historical transitions for similarity retrieval...")
        self.similarity_retriever.build_index(df_trans_segmented, df_reads_cleaned)
        
        # 6. Initialize SHAP Explainer
        df_feat = self.feature_builder.build_features_for_df(df_reads_cleaned)
        self.explainer.initialize(self.risk_classifier.model, df_feat.iloc[:100])
        
        # Start initial simulator grade change (60 GSM to 80 GSM)
        self.simulator.start_grade_transition("Grade_80GSM")
        for _ in range(12): # Warmup 60 seconds of history
            s_step = self.simulator.step()
            self.recent_history_buffer.append(s_step)
            
        self.is_initialized = True
        print("PaperPilot AI inference orchestrator initialized successfully!")
        
        return {
            "risk_metrics": risk_metrics,
            "forecaster_metrics": forecaster_metrics,
            "stab_metrics": stab_metrics
        }

    def get_live_dashboard_state(self) -> Dict[str, Any]:
        """
        Executes one simulator tick and returns full live dashboard payload.
        """
        if not self.is_initialized:
            self.initialize_system()

        step_data = self.simulator.step(noise_std=0.1)
        self.recent_history_buffer.append(step_data)
        if len(self.recent_history_buffer) > 60:
            self.recent_history_buffer.pop(0)

        hist_df = pd.DataFrame(self.recent_history_buffer)
        feat_dict = self.feature_builder.extract_single_step_features(step_data, hist_df)
        feat_df = pd.DataFrame([feat_dict])

        # 1. Predictions
        off_spec_prob = float(self.risk_classifier.predict_probability(feat_df)[0])
        trajectory = self.trajectory_forecaster.predict_trajectory(feat_df)
        stab_time_sec = float(self.stabilization_predictor.predict_remaining_time(feat_df))

        # 2. Recommendation
        recommendation = self.recommendation_engine.generate_recommendation(
            current_state=step_data,
            recent_history=hist_df,
            risk_classifier=self.risk_classifier,
            trajectory_forecaster=self.trajectory_forecaster,
            stabilization_predictor=self.stabilization_predictor,
            similarity_retriever=self.similarity_retriever
        )

        # 3. Explainability
        explanation = self.explainer.explain_prediction(
            current_state=step_data,
            recent_history=hist_df,
            risk_model=self.risk_classifier.model,
            recommendation=recommendation
        )
        recommendation["explanation"] = explanation

        # 4. Status Determination
        status_color = "GREEN"
        if off_spec_prob >= 0.70:
            status_color = "RED"
        elif off_spec_prob >= 0.35:
            status_color = "AMBER"

        return {
            "live_telemetry": step_data,
            "quality_state": {
                "current_basis_weight": step_data["basis_weight"],
                "target_basis_weight": trajectory["target_setpoint"],
                "deviation_gsm": round(step_data["basis_weight"] - trajectory["target_setpoint"], 2),
                "upper_limit_gsm": trajectory["upper_spec_limit"],
                "lower_limit_gsm": trajectory["lower_spec_limit"],
                "unit": "GSM"
            },
            "risk_assessment": {
                "off_spec_probability_pct": int(off_spec_prob * 100),
                "status": status_color,
                "horizon_seconds": 120,
                "time_to_limit_crossing_sec": 75 if off_spec_prob > 0.5 else None,
                "estimated_stab_time_min": round(stab_time_sec / 60.0, 1)
            },
            "forecast_trajectory": trajectory,
            "primary_recommendation": recommendation,
            "root_cause_explanation": explanation
        }

# Global singleton service instance
inference_service = InferenceService()
