import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional

FEATURE_COLUMNS = [
    # Current state
    "basis_weight", "target_deviation", "stock_flow", "filler_flow", 
    "steam_pressure", "speed", "moisture", "ash", "caliper",
    
    # Rate of change / ramps
    "bw_slope", "stock_flow_ramp", "speed_ramp", "steam_ramp",
    
    # Lags (30s, 60s, 90s, 120s = 6, 12, 18, 24 steps)
    "bw_lag_30s", "bw_lag_60s", "bw_lag_90s", "bw_lag_120s",
    "stock_lag_30s", "stock_lag_60s", "speed_lag_30s", "speed_lag_60s",
    
    # Rolling statistics
    "bw_roll_mean_60s", "bw_roll_std_60s", "bw_roll_min_60s", "bw_roll_max_60s",
    "stock_roll_mean_60s", "speed_roll_mean_60s",
    
    # Interactions
    "stock_to_speed_ratio", "steam_x_speed", "filler_to_stock_ratio",
    
    # Transition Context
    "target_basis_weight", "target_diff", "elapsed_transition_time",
    "is_grade_60_to_80", "is_grade_80_to_100", "is_grade_100_to_60",
    
    # Control Behaviour
    "stock_setpoint_error", "speed_setpoint_error", "steam_setpoint_error"
]

class FeatureBuilder:
    """
    Industrial Feature Engineering Pipeline for Paper Machine Grade Changes.
    Generates lag, trend, rolling statistics, physical interaction ratios,
    and control error features for ML risk & trajectory forecasting.
    """
    def __init__(self):
        pass

    def build_features_for_df(
        self,
        df_readings: pd.DataFrame,
        df_transitions: Optional[pd.DataFrame] = None
    ) -> pd.DataFrame:
        """
        Processes multi-transition sensor reading dataframe and appends engineered features.
        """
        df = df_readings.copy()
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df = df.sort_values(["transition_id", "timestamp"]).reset_index(drop=True)
        
        # Helper dictionary for grade targets
        grade_targets = {"Grade_60GSM": 60.0, "Grade_80GSM": 80.0, "Grade_100GSM": 100.0}
        
        processed_groups = []
        
        for trans_id, group in df.groupby("transition_id", sort=False):
            group = group.copy()
            
            # Determine target basis weight
            target_g = group["target_grade"].iloc[0] if "target_grade" in group.columns else "Grade_80GSM"
            source_g = group["current_grade"].iloc[0] if "current_grade" in group.columns else "Grade_60GSM"
            
            target_bw = grade_targets.get(target_g, 80.0)
            source_bw = grade_targets.get(source_g, 60.0)
            
            group["target_basis_weight"] = target_bw
            group["target_diff"] = target_bw - source_bw
            group["target_deviation"] = group["basis_weight"] - target_bw
            
            # Categorical indicators
            group["is_grade_60_to_80"] = float(source_g == "Grade_60GSM" and target_g == "Grade_80GSM")
            group["is_grade_80_to_100"] = float(source_g == "Grade_80GSM" and target_g == "Grade_100GSM")
            group["is_grade_100_to_60"] = float(source_g == "Grade_100GSM" and target_g == "Grade_60GSM")
            
            # Elapsed time
            if "elapsed_seconds" in group.columns:
                group["elapsed_transition_time"] = group["elapsed_seconds"]
            else:
                start_t = group["timestamp"].iloc[0]
                group["elapsed_transition_time"] = (group["timestamp"] - start_t).dt.total_seconds()

            # 1. Rate of Change / Ramps (Diff over 3 steps = 15s)
            group["bw_slope"] = group["basis_weight"].diff(3).fillna(0.0) / 15.0
            group["stock_flow_ramp"] = group["stock_flow"].diff(3).fillna(0.0) / 15.0
            group["speed_ramp"] = group["speed"].diff(3).fillna(0.0) / 15.0
            group["steam_ramp"] = group["steam_pressure"].diff(3).fillna(0.0) / 15.0

            # 2. Lag values (30s=6 steps, 60s=12 steps, 90s=18 steps, 120s=24 steps)
            group["bw_lag_30s"] = group["basis_weight"].shift(6).bfill()
            group["bw_lag_60s"] = group["basis_weight"].shift(12).bfill()
            group["bw_lag_90s"] = group["basis_weight"].shift(18).bfill()
            group["bw_lag_120s"] = group["basis_weight"].shift(24).bfill()
            
            group["stock_lag_30s"] = group["stock_flow"].shift(6).bfill()
            group["stock_lag_60s"] = group["stock_flow"].shift(12).bfill()
            group["speed_lag_30s"] = group["speed"].shift(6).bfill()
            group["speed_lag_60s"] = group["speed"].shift(12).bfill()

            # 3. Rolling Statistics (60s window = 12 steps)
            roll_12 = group["basis_weight"].rolling(window=12, min_periods=1)
            group["bw_roll_mean_60s"] = roll_12.mean()
            group["bw_roll_std_60s"] = roll_12.std().fillna(0.0)
            group["bw_roll_min_60s"] = roll_12.min()
            group["bw_roll_max_60s"] = roll_12.max()
            
            group["stock_roll_mean_60s"] = group["stock_flow"].rolling(window=12, min_periods=1).mean()
            group["speed_roll_mean_60s"] = group["speed"].rolling(window=12, min_periods=1).mean()

            # 4. Interactions
            safe_speed = group["speed"].replace(0, np.nan).fillna(700.0)
            safe_stock = group["stock_flow"].replace(0, np.nan).fillna(50.0)
            
            group["stock_to_speed_ratio"] = group["stock_flow"] / safe_speed
            group["steam_x_speed"] = group["steam_pressure"] * group["speed"]
            group["filler_to_stock_ratio"] = group["filler_flow"] / safe_stock

            # 5. Control Errors
            if "setpoint_stock_flow" in group.columns:
                group["stock_setpoint_error"] = group["setpoint_stock_flow"] - group["stock_flow"]
            else:
                group["stock_setpoint_error"] = 0.0
                
            if "setpoint_speed" in group.columns:
                group["speed_setpoint_error"] = group["setpoint_speed"] - group["speed"]
            else:
                group["speed_setpoint_error"] = 0.0

            if "setpoint_steam_pressure" in group.columns:
                group["steam_setpoint_error"] = group["setpoint_steam_pressure"] - group["steam_pressure"]
            else:
                group["steam_setpoint_error"] = 0.0

            processed_groups.append(group)

        final_df = pd.concat(processed_groups, ignore_index=True)
        return final_df

    def extract_single_step_features(self, step_dict: Dict[str, Any], history_df: pd.DataFrame) -> Dict[str, float]:
        """
        Builds feature dictionary for single real-time inference step given recent history.
        """
        # Append current step to short history window
        combined = pd.concat([history_df, pd.DataFrame([step_dict])], ignore_index=True)
        feat_df = self.build_features_for_df(combined)
        latest_row = feat_df.iloc[-1]
        
        feature_vector = {}
        for col in FEATURE_COLUMNS:
            feature_vector[col] = float(latest_row[col]) if col in latest_row else 0.0
            
        return feature_vector
