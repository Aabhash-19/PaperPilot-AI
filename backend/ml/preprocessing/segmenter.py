import pandas as pd
import numpy as np
from typing import List, Dict, Any

class GradeTransitionSegmenter:
    """
    Segments continuous sensor time-series into discrete grade-change events.
    Applies configurable stabilization rules (e.g., Basis Weight staying within ±2.5% 
    of target for continuous 60 seconds).
    """
    def __init__(self, spec_tolerance_pct: float = 0.025, continuous_stable_sec: int = 60):
        self.spec_tolerance_pct = spec_tolerance_pct
        self.continuous_stable_sec = continuous_stable_sec

    def segment_transitions(self, df_readings: pd.DataFrame, df_transitions_meta: pd.DataFrame) -> pd.DataFrame:
        """
        Calculates exact transition outcome stats: maximum deviation, off-spec duration, 
        stabilization time, and success label.
        """
        enhanced_meta = []
        
        for _, trans_row in df_transitions_meta.iterrows():
            trans_id = trans_row["transition_id"]
            trans_data = df_readings[df_readings["transition_id"] == trans_id].sort_values("timestamp")
            
            if trans_data.empty:
                continue
                
            target_bw = trans_data.iloc[-1]["basis_weight"] # Or target grade target
            # Use grade recipe target if target_grade is available
            target_g = trans_row.get("target_grade")
            if target_g == "Grade_60GSM":
                target_bw = 60.0
            elif target_g == "Grade_80GSM":
                target_bw = 80.0
            elif target_g == "Grade_100GSM":
                target_bw = 100.0

            upper_limit = target_bw * (1 + self.spec_tolerance_pct)
            lower_limit = target_bw * (1 - self.spec_tolerance_pct)

            bw_series = trans_data["basis_weight"].values
            is_off_spec = (bw_series > upper_limit) | (bw_series < lower_limit)
            
            off_spec_duration_sec = int(is_off_spec.sum() * 5)
            max_dev_pct = float(np.max(np.abs(bw_series - target_bw) / target_bw))
            
            # Find continuous stabilization time
            stable_consecutive_needed = int(self.continuous_stable_sec / 5)
            stable_counter = 0
            stabilization_time_sec = len(bw_series) * 5 # Default max
            
            for i, off in enumerate(is_off_spec):
                if not off:
                    stable_counter += 1
                    if stable_counter >= stable_consecutive_needed:
                        stabilization_time_sec = (i - stable_consecutive_needed + 1) * 5
                        break
                else:
                    stable_counter = 0
                    
            enhanced_meta.append({
                "transition_id": trans_id,
                "machine_id": trans_row.get("machine_id", "PM-01"),
                "source_grade": trans_row.get("source_grade"),
                "target_grade": trans_row.get("target_grade"),
                "start_time": trans_row.get("start_time"),
                "stable_time": trans_row.get("stable_time"),
                "stabilization_duration": stabilization_time_sec,
                "off_spec_duration_sec": off_spec_duration_sec,
                "maximum_deviation": round(max_dev_pct, 4),
                "is_successful": bool(max_dev_pct <= 0.05 and stabilization_time_sec <= 300)
            })
            
        return pd.DataFrame(enhanced_meta)
