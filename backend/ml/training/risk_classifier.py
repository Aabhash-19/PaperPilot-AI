import numpy as np
import pandas as pd
import joblib
import os
from typing import Dict, Tuple, Any, List
from lightgbm import LGBMClassifier
from sklearn.metrics import recall_score, precision_score, f1_score, roc_auc_score, confusion_matrix
from backend.ml.features.feature_builder import FEATURE_COLUMNS, FeatureBuilder

class OffSpecRiskClassifier:
    """
    Predicts whether Basis Weight will cross the ±2.5% quality specification limit 
    within a target time horizon (e.g., 120 seconds).
    Strictly uses whole-transition grouping for train/test splits to avoid data leakage.
    """
    def __init__(self, horizon_seconds: int = 120, spec_tolerance_pct: float = 0.025):
        self.horizon_seconds = horizon_seconds
        self.horizon_steps = int(horizon_seconds / 5) # 24 steps for 120s
        self.spec_tolerance_pct = spec_tolerance_pct
        self.model = LGBMClassifier(
            n_estimators=150,
            learning_rate=0.05,
            max_depth=5,
            num_leaves=31,
            random_state=42,
            verbose=-1
        )
        self.feature_builder = FeatureBuilder()
        self.is_trained = False

    def _create_risk_labels(self, df_features: pd.DataFrame) -> pd.DataFrame:
        """
        Calculates ground truth risk label: 1 if Basis Weight crosses upper or lower spec limit 
        within the next `horizon_steps`, 0 otherwise.
        """
        df = df_features.copy()
        df["target_risk"] = 0
        
        processed_groups = []
        for trans_id, group in df.groupby("transition_id", sort=False):
            group = group.copy()
            target_bw = group["target_basis_weight"].iloc[0]
            upper_lim = target_bw * (1 + self.spec_tolerance_pct)
            lower_lim = target_bw * (1 - self.spec_tolerance_pct)
            
            bw_values = group["basis_weight"].values
            n_rows = len(bw_values)
            labels = np.zeros(n_rows, dtype=int)
            
            for i in range(n_rows):
                future_window = bw_values[i : min(i + self.horizon_steps, n_rows)]
                is_off = np.any((future_window > upper_lim) | (future_window < lower_lim))
                labels[i] = int(is_off)
                
            group["target_risk"] = labels
            processed_groups.append(group)
            
        return pd.concat(processed_groups, ignore_index=True)

    def train(self, df_readings: pd.DataFrame, test_size: float = 0.25) -> Dict[str, float]:
        """
        Trains the off-spec risk classifier using entire transition splits.
        """
        # 1. Feature Engineering
        df_feat = self.feature_builder.build_features_for_df(df_readings)
        df_labeled = self._create_risk_labels(df_feat)
        
        # 2. Transition-level Train/Test Split (Prevent Data Leakage)
        unique_transitions = df_labeled["transition_id"].unique()
        np.random.seed(42)
        np.random.shuffle(unique_transitions)
        
        n_test = int(len(unique_transitions) * test_size)
        test_trans_ids = set(unique_transitions[:n_test])
        train_trans_ids = set(unique_transitions[n_test:])
        
        train_mask = df_labeled["transition_id"].isin(train_trans_ids)
        test_mask = df_labeled["transition_id"].isin(test_trans_ids)
        
        X_train = df_labeled.loc[train_mask, FEATURE_COLUMNS]
        y_train = df_labeled.loc[train_mask, "target_risk"]
        
        X_test = df_labeled.loc[test_mask, FEATURE_COLUMNS]
        y_test = df_labeled.loc[test_mask, "target_risk"]
        
        # 3. Fit LightGBM Model
        self.model.fit(X_train, y_train)
        self.is_trained = True
        
        # 4. Evaluate Metrics
        y_pred = self.model.predict(X_test)
        y_prob = self.model.predict_proba(X_test)[:, 1]
        
        tn, fp, fn, tp = confusion_matrix(y_test, y_pred, labels=[0, 1]).ravel()
        
        metrics = {
            "recall": float(recall_score(y_test, y_pred, zero_division=0)),
            "precision": float(precision_score(y_test, y_pred, zero_division=0)),
            "f1": float(f1_score(y_test, y_pred, zero_division=0)),
            "roc_auc": float(roc_auc_score(y_test, y_prob)) if len(np.unique(y_test)) > 1 else 1.0,
            "false_alarm_rate": float(fp / max(fp + tn, 1)),
            "warning_lead_time_sec": self.horizon_seconds
        }
        
        return metrics

    def predict_probability(self, X_features: pd.DataFrame) -> np.ndarray:
        if not self.is_trained:
            raise RuntimeError("Risk classifier model is not trained yet.")
        return self.model.predict_proba(X_features[FEATURE_COLUMNS])[:, 1]

    def save(self, filepath: str = "models/risk_classifier.joblib"):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        joblib.dump({"model": self.model, "horizon": self.horizon_seconds}, filepath)

    def load(self, filepath: str = "models/risk_classifier.joblib"):
        data = joblib.load(filepath)
        self.model = data["model"]
        self.horizon_seconds = data["horizon"]
        self.is_trained = True
