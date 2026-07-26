import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional
from simulator.paper_machine import DEFAULT_RECIPES, GradeRecipe
from backend.ml.features.feature_builder import FeatureBuilder

class RecommendationEngine:
    """
    3-Layer Safety-Constrained Recommendation & Counterfactual Optimization Engine.
    Layer 1: Recipe & Equipment Safety Rules
    Layer 2: Historical Operator Action Alignment
    Layer 3: Counterfactual Multi-Objective Optimization
    """
    def __init__(self, recipes: Optional[Dict[str, GradeRecipe]] = None):
        self.recipes = recipes or DEFAULT_RECIPES
        self.feature_builder = FeatureBuilder()

    def generate_recommendation(
        self,
        current_state: Dict[str, Any],
        recent_history: pd.DataFrame,
        risk_classifier,
        trajectory_forecaster,
        stabilization_predictor,
        similarity_retriever
    ) -> Dict[str, Any]:
        """
        Generates safe setpoint recommendations and estimates expected risk & stabilization improvement.
        """
        target_grade = current_state.get("target_grade", "Grade_80GSM")
        recipe = self.recipes.get(target_grade, self.recipes["Grade_80GSM"])
        
        # Current Setpoints & Actuals
        curr_stock = current_state.get("stock_flow", recipe.target_stock_flow)
        curr_steam = current_state.get("steam_pressure", recipe.target_steam_pressure)
        curr_speed = current_state.get("speed", recipe.target_speed)
        
        # 1. LAYER 1: Validate Sensor Quality & Safety Constraints
        if current_state.get("data_stale", False) or current_state.get("sensor_fault", False):
            return {
                "recommendation_id": f"REC_{int(pd.Timestamp.now().timestamp())}",
                "status": "SUPPRESSED",
                "reason": "Sensor data is stale or unreliable. AI advisory suppressed for safety.",
                "actions": [],
                "risk_before": 0.0,
                "risk_after": 0.0,
                "confidence": 0.0
            }

        # Predict current risk & trajectory with existing features
        feat_dict = self.feature_builder.extract_single_step_features(current_state, recent_history)
        feat_df = pd.DataFrame([feat_dict])
        
        risk_before = float(risk_classifier.predict_probability(feat_df)[0])
        time_before = float(stabilization_predictor.predict_remaining_time(feat_df))

        # If risk is very low (< 0.15), process is on target
        if risk_before < 0.15:
            return {
                "recommendation_id": f"REC_{int(pd.Timestamp.now().timestamp())}",
                "status": "STABLE",
                "reason": "Process is currently stable inside quality specifications.",
                "actions": [
                    {
                        "variable": "Stock Flow",
                        "current": curr_stock,
                        "recommended": curr_stock,
                        "unit": "L/min",
                        "safe_range": f"{recipe.min_stock_flow}-{recipe.max_stock_flow}",
                        "action_type": "HOLD",
                        "reason": "Maintain stock flow on target trajectory"
                    },
                    {
                        "variable": "Machine Speed",
                        "current": curr_speed,
                        "recommended": curr_speed,
                        "unit": "m/min",
                        "safe_range": f"{recipe.min_speed}-{recipe.max_speed}",
                        "action_type": "HOLD",
                        "reason": "Speed is steady"
                    }
                ],
                "risk_before": round(risk_before, 3),
                "risk_after": round(risk_before, 3),
                "stab_time_before_min": round(time_before / 60.0, 1),
                "stab_time_after_min": round(time_before / 60.0, 1),
                "confidence": 0.95
            }

        # 2. LAYER 2 & 3: Counterfactual Candidate Search over Setpoint Adjustments
        # Grid of candidate adjustments: stock flow (±4%), steam pressure (±0.4 bar), speed hold/ramp
        best_candidate = None
        best_cost = 9999.0
        best_risk_after = risk_before
        best_time_after = time_before

        stock_deltas = [-0.04, -0.025, -0.015, 0.0, 0.018, 0.03] # percentage change
        steam_deltas = [-0.2, 0.0, 0.2] # bar change
        speed_actions = ["HOLD", "RAMP"]

        for d_stock_pct in stock_deltas:
            cand_stock = curr_stock * (1 + d_stock_pct)
            
            # Layer 1 Safety Bounds Check
            if cand_stock < recipe.min_stock_flow or cand_stock > recipe.max_stock_flow:
                continue
                
            for d_steam in steam_deltas:
                cand_steam = curr_steam + d_steam
                if cand_steam < recipe.min_steam_pressure or cand_steam > recipe.max_steam_pressure:
                    continue
                    
                for spd_act in speed_actions:
                    # Simulate counterfactual state features
                    sim_state = feat_dict.copy()
                    sim_state["stock_flow"] = cand_stock
                    sim_state["steam_pressure"] = cand_steam
                    sim_state["stock_to_speed_ratio"] = cand_stock / max(curr_speed, 100.0)
                    
                    sim_df = pd.DataFrame([sim_state])
                    sim_risk = float(risk_classifier.predict_probability(sim_df)[0])
                    sim_time = float(stabilization_predictor.predict_remaining_time(sim_df))
                    
                    action_size = abs(d_stock_pct) * 10.0 + abs(d_steam) * 2.0
                    total_cost = sim_risk + (sim_time / 300.0) * 0.3 + action_size * 0.1
                    
                    if total_cost < best_cost:
                        best_cost = total_cost
                        best_candidate = {
                            "stock_flow": cand_stock,
                            "steam_pressure": cand_steam,
                            "speed_action": spd_act,
                            "d_stock_pct": d_stock_pct
                        }
                        best_risk_after = sim_risk
                        best_time_after = sim_time

        if best_candidate is None:
            best_candidate = {
                "stock_flow": curr_stock,
                "steam_pressure": curr_steam,
                "speed_action": "HOLD",
                "d_stock_pct": 0.0
            }

        # Retrieve evidence from similarity search
        evidence = similarity_retriever.retrieve_similar(
            current_state.get("current_grade", "Grade_60GSM"),
            target_grade,
            current_state.get("basis_weight", 60.0),
            curr_stock,
            curr_speed,
            curr_steam
        )

        d_pct_str = f"{best_candidate['d_stock_pct']*100:+.1f}%"
        
        actions_out = [
            {
                "variable": "Stock Flow",
                "current": round(curr_stock, 1),
                "recommended": round(best_candidate["stock_flow"], 1),
                "unit": "L/min",
                "safe_range": f"{recipe.min_stock_flow}-{recipe.max_stock_flow}",
                "action_type": "ADJUST" if abs(best_candidate['d_stock_pct']) > 0.005 else "HOLD",
                "reason": f"Adjust stock flow setpoint by {d_pct_str} to eliminate Basis Weight deviation overshoot."
            },
            {
                "variable": "Steam Pressure",
                "current": round(curr_steam, 1),
                "recommended": round(best_candidate["steam_pressure"], 1),
                "unit": "bar",
                "safe_range": f"{recipe.min_steam_pressure}-{recipe.max_steam_pressure}",
                "action_type": "ADJUST" if abs(best_candidate["steam_pressure"] - curr_steam) > 0.05 else "HOLD",
                "reason": "Improve drying thermal response and lock moisture target."
            },
            {
                "variable": "Machine Speed",
                "current": round(curr_speed, 1),
                "recommended": "HOLD" if best_candidate["speed_action"] == "HOLD" else round(curr_speed, 1),
                "unit": "m/min",
                "safe_range": f"{recipe.min_speed}-{recipe.max_speed}",
                "action_type": "HOLD",
                "reason": "Hold machine speed for 60s to allow stock flow response to catch up."
            }
        ]

        return {
            "recommendation_id": f"REC_{int(pd.Timestamp.now().timestamp())}",
            "status": "RECOMMENDED",
            "actions": actions_out,
            "risk_before": round(risk_before, 2),
            "risk_after": round(max(0.05, best_risk_after), 2),
            "stab_time_before_min": round(time_before / 60.0, 1),
            "stab_time_after_min": round(max(1.5, best_time_after / 60.0), 1),
            "confidence": round(0.85 + (evidence["successful_count"] / max(evidence["matched_count"], 1)) * 0.1, 2),
            "evidence_summary": evidence["summary_evidence"],
            "sources": ["LightGBM Risk Model", "Recipe Safety Constraints", f"{evidence['matched_count']} Historical Transitions"]
        }
