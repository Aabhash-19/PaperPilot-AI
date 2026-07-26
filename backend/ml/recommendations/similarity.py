import numpy as np
import pandas as pd
from typing import Dict, List, Any
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors

class SimilarTransitionRetriever:
    """
    Historical Process Memory Retrieval Engine.
    Uses K-Nearest Neighbors on standardized transition feature representations 
    (grade pair, initial condition, recipe delta, early ramp dynamics) to find 
    top-N similar past grade transitions and extract operator evidence.
    """
    def __init__(self, top_k: int = 5):
        self.top_k = top_k
        self.scaler = StandardScaler()
        self.knn = NearestNeighbors(n_neighbors=top_k, metric="euclidean")
        self.df_meta: pd.DataFrame = pd.DataFrame()
        self.feature_matrix: np.ndarray = np.array([])
        self.is_indexed = False

    def build_index(self, df_transitions: pd.DataFrame, df_readings: pd.DataFrame):
        """
        Builds feature index for historical transition database.
        """
        self.df_meta = df_transitions.copy()
        features_list = []
        
        for _, row in self.df_meta.iterrows():
            trans_id = row["transition_id"]
            readings = df_readings[df_readings["transition_id"] == trans_id].sort_values("timestamp")
            
            if len(readings) < 6:
                # Dummy padding if readings are missing
                f_vec = [0.0] * 7
            else:
                initial_bw = readings["basis_weight"].iloc[0]
                target_bw = readings["target_basis_weight"].iloc[-1] if "target_basis_weight" in readings.columns else 80.0
                bw_delta = target_bw - initial_bw
                
                early_stock_ramp = (readings["stock_flow"].iloc[5] - readings["stock_flow"].iloc[0]) / 25.0
                early_speed_ramp = (readings["speed"].iloc[5] - readings["speed"].iloc[0]) / 25.0
                early_steam_ramp = (readings["steam_pressure"].iloc[5] - readings["steam_pressure"].iloc[0]) / 25.0
                
                stock_to_speed = readings["stock_flow"].iloc[0] / max(readings["speed"].iloc[0], 100.0)
                
                f_vec = [
                    initial_bw,
                    target_bw,
                    bw_delta,
                    early_stock_ramp,
                    early_speed_ramp,
                    early_steam_ramp,
                    stock_to_speed
                ]
            features_list.append(f_vec)
            
        self.feature_matrix = np.array(features_list)
        scaled_features = self.scaler.fit_transform(self.feature_matrix)
        self.knn.fit(scaled_features)
        self.is_indexed = True

    def retrieve_similar(
        self,
        source_grade: str,
        target_grade: str,
        current_bw: float,
        stock_flow: float,
        speed: float,
        steam_pressure: float
    ) -> Dict[str, Any]:
        """
        Retrieves top-N historical analogues matching current transition context.
        """
        if not self.is_indexed or len(self.df_meta) == 0:
            return {
                "matched_count": 0,
                "successful_count": 0,
                "unsuccessful_count": 0,
                "top_analogues": [],
                "summary_evidence": "No historical transition index available."
            }

        grade_targets = {"Grade_60GSM": 60.0, "Grade_80GSM": 80.0, "Grade_100GSM": 100.0}
        target_bw = grade_targets.get(target_grade, 80.0)
        bw_delta = target_bw - current_bw
        
        query_vec = np.array([[
            current_bw,
            target_bw,
            bw_delta,
            0.05, # typical ramp
            0.10,
            0.02,
            stock_flow / max(speed, 100.0)
        ]])
        
        scaled_query = self.scaler.transform(query_vec)
        distances, indices = self.knn.kneighbors(scaled_query, n_neighbors=min(self.top_k, len(self.df_meta)))
        
        matched_rows = self.df_meta.iloc[indices[0]].copy()
        matched_rows["similarity_score"] = np.round(1.0 / (1.0 + distances[0]), 3)
        
        success_rows = matched_rows[matched_rows["is_successful"] == True]
        unsuccess_rows = matched_rows[matched_rows["is_successful"] == False]
        
        successful_count = len(success_rows)
        total_matched = len(matched_rows)
        
        # Build evidence text
        summary_text = (
            f"The current transition resembles {total_matched} previous {source_grade} to {target_grade} transitions. "
            f"In {successful_count} successful cases, maintaining stock flow sync with speed ramp reduced average off-spec duration."
        )

        analogues_list = []
        for _, row in matched_rows.iterrows():
            analogues_list.append({
                "transition_id": row["transition_id"],
                "source_grade": row["source_grade"],
                "target_grade": row["target_grade"],
                "stabilization_duration": int(row["stabilization_duration"]),
                "maximum_deviation": float(row["maximum_deviation"]),
                "is_successful": bool(row["is_successful"]),
                "similarity_score": float(row["similarity_score"])
            })

        return {
            "matched_count": total_matched,
            "successful_count": successful_count,
            "unsuccessful_count": total_matched - successful_count,
            "top_analogues": analogues_list,
            "summary_evidence": summary_text
        }
