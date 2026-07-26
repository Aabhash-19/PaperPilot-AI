import numpy as np
import pandas as pd
import joblib
import os
from typing import Dict, Any
from lightgbm import LGBMRegressor
from sklearn.metrics import mean_absolute_error
from backend.ml.features.feature_builder import FEATURE_COLUMNS, FeatureBuilder

class StabilizationTimePredictor:
    """
    Predicts estimated remaining stabilization time (in seconds) 
    for the current grade change to settle within quality limits.
    """
    def __init__(self):
        self.model = LGBMRegressor(
            n_estimators=100,
            learning_rate=0.05,
            max_depth=4,
            random_state=42,
            verbose=-1
        )
        self.feature_builder = FeatureBuilder()
        self.is_trained = False

    def train(self, df_readings: pd.DataFrame, df_transitions: pd.DataFrame) -> Dict[str, float]:
        """
        Trains stabilization time regressor on historical transition data.
        """
        df_feat = self.feature_builder.build_features_for_df(df_readings)
        
        # Merge transition stabilization duration
        trans_map = df_transitions.set_index("transition_id")["stabilization_duration"].to_dict()
        df_feat["total_stab_duration"] = df_feat["transition_id"].map(trans_map)
        df_feat["remaining_stab_time"] = np.maximum(0, df_feat["total_stab_duration"] - df_feat["elapsed_transition_time"])
        
        valid_df = df_feat.dropna(subset=["remaining_stab_time"]).copy()
        
        # Transition split
        unique_transitions = valid_df["transition_id"].unique()
        np.random.seed(42)
        np.random.shuffle(unique_transitions)
        
        n_test = int(len(unique_transitions) * 0.25)
        test_ids = set(unique_transitions[:n_test])
        train_ids = set(unique_transitions[n_test:])
        
        X_tr = valid_df.loc[valid_df["transition_id"].isin(train_ids), FEATURE_COLUMNS]
        y_tr = valid_df.loc[valid_df["transition_id"].isin(train_ids), "remaining_stab_time"]
        
        X_te = valid_df.loc[valid_df["transition_id"].isin(test_ids), FEATURE_COLUMNS]
        y_te = valid_df.loc[valid_df["transition_id"].isin(test_ids), "remaining_stab_time"]
        
        self.model.fit(X_tr, y_tr)
        self.is_trained = True
        
        y_pred = self.model.predict(X_te)
        mae = float(mean_absolute_error(y_te, y_pred))
        
        return {"stabilization_time_mae_sec": round(mae, 2)}

    def predict_remaining_time(self, X_features: pd.DataFrame) -> float:
        if not self.is_trained:
            return 180.0
        pred = float(self.model.predict(X_features[FEATURE_COLUMNS])[-1])
        return max(0.0, round(pred, 1))

    def save(self, filepath: str = "models/stabilization_predictor.joblib"):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        joblib.dump({"model": self.model}, filepath)

    def load(self, filepath: str = "models/stabilization_predictor.joblib"):
        data = joblib.load(filepath)
        self.model = data["model"]
        self.is_trained = True
