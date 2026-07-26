from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, Text, JSON, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
import datetime
import os

Base = declarative_base()

class GradeTransitionModel(Base):
    __tablename__ = "grade_transitions"

    transition_id = Column(String, primary_key=True)
    machine_id = Column(String, default="PM-01")
    source_grade = Column(String, nullable=False)
    target_grade = Column(String, nullable=False)
    start_time = Column(String, nullable=False)
    stable_time = Column(String, nullable=True)
    stabilization_duration = Column(Float, nullable=True)
    maximum_deviation = Column(Float, nullable=True)
    is_successful = Column(Boolean, default=True)

class SensorReadingModel(Base):
    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    transition_id = Column(String, nullable=False)
    timestamp = Column(String, nullable=False)
    basis_weight = Column(Float, nullable=False)
    stock_flow = Column(Float, nullable=False)
    filler_flow = Column(Float, nullable=False)
    steam_pressure = Column(Float, nullable=False)
    speed = Column(Float, nullable=False)
    moisture = Column(Float, nullable=False)
    ash = Column(Float, nullable=False)
    caliper = Column(Float, nullable=False)

class OperatorActionModel(Base):
    __tablename__ = "operator_actions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    transition_id = Column(String, nullable=False)
    timestamp = Column(String, nullable=False)
    variable = Column(String, nullable=False)
    previous_value = Column(Float, nullable=False)
    new_value = Column(Float, nullable=False)
    reason = Column(String, nullable=True)

class PredictionModel(Base):
    __tablename__ = "predictions"

    prediction_id = Column(String, primary_key=True)
    transition_id = Column(String, nullable=False)
    horizon = Column(Integer, nullable=False)
    probability = Column(Float, nullable=False)
    forecast = Column(JSON, nullable=True)
    model_version = Column(String, default="v1.0.0")

class RecommendationModel(Base):
    __tablename__ = "recommendations"

    recommendation_id = Column(String, primary_key=True)
    transition_id = Column(String, nullable=True)
    risk_before = Column(Float, nullable=False)
    risk_after = Column(Float, nullable=False)
    actions = Column(JSON, nullable=False)
    confidence = Column(Float, nullable=False)
    sources = Column(JSON, nullable=False)
    explanation = Column(JSON, nullable=False)

class RecommendationFeedbackModel(Base):
    __tablename__ = "recommendation_feedback"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recommendation_id = Column(String, nullable=False)
    decision = Column(String, nullable=False) # Accept, Reject, Modify, Already Performed, Not Safe, Not Relevant
    modified_action = Column(JSON, nullable=True)
    rejection_reason = Column(String, nullable=True)
    observed_result = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

class ModelVersionModel(Base):
    __tablename__ = "model_versions"

    name = Column(String, primary_key=True)
    version = Column(String, primary_key=True)
    training_data_range = Column(String, nullable=True)
    metrics = Column(JSON, nullable=False)
    deployment_status = Column(String, default="ACTIVE")

# SQLite / PostgreSQL Engine Setup
DB_PATH = os.getenv("DATABASE_URL", "sqlite:///./paperpilot.db")
engine = create_engine(DB_PATH, connect_args={"check_same_thread": False} if "sqlite" in DB_PATH else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
