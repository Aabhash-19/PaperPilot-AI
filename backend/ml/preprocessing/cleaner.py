import pandas as pd
import numpy as np
from typing import Dict, Tuple, Any

class DataCleaner:
    """
    Industrial Sensor Data Cleaning and Validation Pipeline.
    Handles timestamp alignment, spike detection, frozen sensor identification,
    resampling, and sensor health metrics calculations.
    """
    def __init__(self, resample_interval: str = "5s"):
        self.resample_interval = resample_interval

    def clean_sensor_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Cleans continuous sensor readings dataframe.
        Returns cleaned DataFrame and data quality diagnostics report.
        """
        df = df.copy()
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df = df.sort_values("timestamp").reset_index(drop=True)
        
        quality_flags = {
            "missing_rate": 0.0,
            "frozen_sensor_duration_sec": 0,
            "outliers_detected": 0
        }

        # 1. Missing Value Rate
        total_cells = df.size
        missing_cells = df.isnull().sum().sum()
        quality_flags["missing_rate"] = float(missing_cells / max(total_cells, 1))

        # Fill short missing gaps with forward fill, then backward fill
        numerical_cols = [
            "basis_weight", "stock_flow", "filler_flow", "steam_pressure",
            "speed", "moisture", "ash", "caliper"
        ]
        
        for col in numerical_cols:
            if col in df.columns:
                df[col] = df[col].ffill().bfill()

        # 2. Spike Detection & Filtering using Rolling Z-Score / IQR
        for col in numerical_cols:
            if col in df.columns:
                median = df[col].median()
                std = df[col].std()
                if std > 0:
                    z_scores = np.abs((df[col] - median) / std)
                    outliers = z_scores > 5.0 # Spike threshold
                    quality_flags["outliers_detected"] += int(outliers.sum())
                    # Clip physical outliers
                    lower_limit = median - 4.5 * std
                    upper_limit = median + 4.5 * std
                    df[col] = np.clip(df[col], lower_limit, upper_limit)

        # 3. Frozen Sensor Detection (variance = 0 over a 1-minute window)
        if len(df) > 12:
            for col in ["basis_weight", "speed"]:
                rolling_std = df[col].rolling(window=12, min_periods=6).std()
                frozen_count = (rolling_std == 0.0).sum()
                quality_flags["frozen_sensor_duration_sec"] += int(frozen_count * 5)

        # 4. Smoothing high frequency noise without destroying transients (low-pass filter)
        for col in ["basis_weight", "stock_flow", "steam_pressure"]:
            df[f"{col}_raw"] = df[col]
            df[col] = df[col].rolling(window=3, min_periods=1, center=True).mean()

        return df, quality_flags
