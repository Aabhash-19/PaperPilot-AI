import pytest
import pandas as pd
from simulator.paper_machine import PaperMachineSimulator
from backend.ml.preprocessing.cleaner import DataCleaner
from backend.ml.preprocessing.segmenter import GradeTransitionSegmenter
from backend.ml.features.feature_builder import FeatureBuilder
from backend.ml.training.risk_classifier import OffSpecRiskClassifier
from backend.ml.forecasting.trajectory_forecaster import BasisWeightTrajectoryForecaster

def test_paper_machine_simulator():
    sim = PaperMachineSimulator()
    step_res = sim.step()
    assert "basis_weight" in step_res
    assert "stock_flow" in step_res
    assert step_res["basis_weight"] > 0

def test_data_cleaning_and_features():
    sim = PaperMachineSimulator()
    df_trans, df_reads = sim.generate_transition_dataset(num_transitions=5)
    
    cleaner = DataCleaner()
    df_cleaned, flags = cleaner.clean_sensor_data(df_reads)
    assert len(df_cleaned) == len(df_reads)
    assert "missing_rate" in flags

    fb = FeatureBuilder()
    df_feat = fb.build_features_for_df(df_cleaned)
    assert "stock_to_speed_ratio" in df_feat.columns
    assert "bw_slope" in df_feat.columns

def test_ml_pipeline_training():
    sim = PaperMachineSimulator()
    df_trans, df_reads = sim.generate_transition_dataset(num_transitions=10)
    
    cleaner = DataCleaner()
    df_cleaned, _ = cleaner.clean_sensor_data(df_reads)
    
    clf = OffSpecRiskClassifier(horizon_seconds=120)
    metrics = clf.train(df_cleaned)
    assert "recall" in metrics
    assert clf.is_trained
    
    forecaster = BasisWeightTrajectoryForecaster()
    f_metrics = forecaster.train(df_cleaned)
    assert "mae" in f_metrics
    assert forecaster.is_trained
