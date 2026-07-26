import numpy as np
import pandas as pd
import joblib
import os
from typing import Dict, List, Tuple, Any
from lightgbm import LGBMRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error
from backend.ml.features.feature_builder import FEATURE_COLUMNS, FeatureBuilder

class BasisWeightTrajectoryForecaster:
    """
    Direct Multi-Horizon Trajectory Forecaster for Basis Weight (GSM).
    Predicts Basis Weight over future time steps (e.g. t+5s, t+30s, t+60s, ..., t+180s).
    """
    def __init__(self, forecast_horizon_sec: int = 180, step_size_sec: int = 5):
        self.forecast_horizon_sec = forecast_horizon_sec
        self.step_size_sec = step_size_sec
        self.num_steps = forecast_horizon_sec // step_size_sec # 36 steps
        
        # We train direct models for key horizons to be fast and accurate
        self.target_offsets = [1, 3, 6, 12, 18, 24, 30, 36] # 5s, 15s, 30s, 60s, 90s, 120s, 150s, 180s
        self.models: Dict[int, LGBMRegressor] = {}
        self.feature_builder = FeatureBuilder()
        self.is_trained = False

    def train(self, df_readings: pd.DataFrame, test_size: float = 0.25) -> Dict[str, float]:
        """
        Trains direct regressors for each forecast horizon.
        """
        df_feat = self.feature_builder.build_features_for_df(df_readings)
        
        # Transition-level split
        unique_transitions = df_feat["transition_id"].unique()
        np.random.seed(42)
        np.random.shuffle(unique_transitions)
        
        n_test = int(len(unique_transitions) * test_size)
        test_trans_ids = set(unique_transitions[:n_test])
        train_trans_ids = set(unique_transitions[n_test:])
        
        train_mask = df_feat["transition_id"].isin(train_trans_ids)
        test_mask = df_feat["transition_id"].isin(test_trans_ids)
        
        test_maes = []
        test_rmses = []
        
        for offset in self.target_offsets:
            # Shift target basis weight into the future for each offset within transition
            df_feat[f"target_bw_offset_{offset}"] = df_feat.groupby("transition_id")["basis_weight"].shift(-offset)
            
            valid_mask = df_feat[f"target_bw_offset_{offset}"].notnull()
            
            X_tr = df_feat.loc[train_mask & valid_mask, FEATURE_COLUMNS]
            y_tr = df_feat.loc[train_mask & valid_mask, f"target_bw_offset_{offset}"]
            
            X_te = df_feat.loc[test_mask & valid_mask, FEATURE_COLUMNS]
            y_te = df_feat.loc[test_mask & valid_mask, f"target_bw_offset_{offset}"]
            
            reg = LGBMRegressor(
                n_estimators=100,
                learning_rate=0.05,
                max_depth=4,
                random_state=42,
                verbose=-1
            )
            reg.fit(X_tr, y_tr)
            self.models[offset] = reg
            
            y_pred = reg.predict(X_te)
            test_maes.append(mean_absolute_error(y_te, y_pred))
            test_rmses.append(root_mean_squared_error(y_te, y_pred))
            
        self.is_trained = True
        
        return {
            "mae": float(np.mean(test_maes)),
            "rmse": float(np.mean(test_rmses)),
            "max_trajectory_error": float(np.max(test_rmses) * 1.5)
        }

    def predict_trajectory(self, X_current_features: pd.DataFrame) -> Dict[str, Any]:
        """
        Forecasts Basis Weight trajectory array over future seconds [0, 5, 10, ..., 180].
        Returns time points, predicted values, and upper/lower confidence bounds.
        """
        if not self.is_trained:
            raise RuntimeError("Trajectory forecaster is not trained yet.")
            
        time_points = [0]
        predicted_bw = [float(X_current_features["basis_weight"].iloc[-1])]
        
        # Interpolate between key target offsets
        offset_preds = {}
        for offset in self.target_offsets:
            pred_val = float(self.models[offset].predict(X_current_features[FEATURE_COLUMNS])[-1])
            offset_preds[offset * 5] = pred_val
            
        # Build smooth trajectory up to 180 seconds
        for sec in range(5, self.forecast_horizon_sec + 1, 5):
            time_points.append(sec)
            if sec in offset_preds:
                predicted_bw.append(round(offset_preds[sec], 2))
            else:
                # Piecewise linear interpolation
                prev_known = max([k for k in offset_preds.keys() if k < sec], default=0)
                next_known = min([k for k in offset_preds.keys() if k > sec], default=180)
                
                v_prev = offset_preds[prev_known] if prev_known in offset_preds else predicted_bw[0]
                v_next = offset_preds[next_known]
                
                frac = (sec - prev_known) / max(next_known - prev_known, 1)
                interp_v = v_prev + frac * (v_next - v_prev)
                predicted_bw.append(round(float(interp_v), 2))

        # Estimate confidence interval (widens over time horizon)
        conf_upper = []
        conf_lower = []
        for i, t in enumerate(time_points):
            uncertainty = 0.2 + (t / 180.0) * 1.2 # Expands up to ±1.4 GSM at 3 minutes
            conf_upper.append(round(predicted_bw[i] + uncertainty, 2))
            conf_lower.append(round(predicted_bw[i] - uncertainty, 2))
            
        target_bw = float(X_current_features["target_basis_weight"].iloc[-1])
        upper_spec = round(target_bw * 1.025, 2)
        lower_spec = round(target_bw * 0.975, 2)

        return {
            "timestamps_sec": time_points,
            "predicted_basis_weight": predicted_bw,
            "confidence_upper": conf_upper,
            "confidence_lower": conf_lower,
            "target_setpoint": target_bw,
            "upper_spec_limit": upper_spec,
            "lower_spec_limit": lower_spec
        }

    def save(self, filepath: str = "models/trajectory_forecaster.joblib"):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        joblib.dump({"models": self.models}, filepath)

    def load(self, filepath: str = "models/trajectory_forecaster.joblib"):
        data = joblib.load(filepath)
        self.models = data["models"]
        self.is_trained = True
