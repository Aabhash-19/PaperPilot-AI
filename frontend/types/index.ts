export interface QualityState {
  current_basis_weight: number;
  target_basis_weight: number;
  deviation_gsm: number;
  upper_limit_gsm: number;
  lower_limit_gsm: number;
  unit: string;
}

export interface RiskAssessment {
  off_spec_probability_pct: number;
  status: 'GREEN' | 'AMBER' | 'RED';
  horizon_seconds: number;
  time_to_limit_crossing_sec: number | null;
  estimated_stab_time_min: number;
}

export interface ForecastTrajectory {
  timestamps_sec: number[];
  predicted_basis_weight: number[];
  confidence_upper: number[];
  confidence_lower: number[];
  target_setpoint: number;
  upper_spec_limit: number;
  lower_spec_limit: number;
}

export interface ActionItem {
  variable: string;
  current: number | string;
  recommended: number | string;
  unit: string;
  safe_range: string;
  action_type: 'ADJUST' | 'HOLD';
  reason: string;
}

export interface RootCauseItem {
  feature: string;
  readable_name: string;
  value: number;
  shap_contribution: number;
  impact: 'INCREASES_RISK' | 'REDUCES_RISK';
}

export interface GroundedExplanation {
  questions: {
    what_may_happen: string;
    when: string;
    why: string;
    what_should_change: string;
    what_evidence_supports_it: string;
    prediction_confidence: string;
    recommendation_confidence: string;
  };
  top_root_causes: RootCauseItem[];
  shap_waterfall: Record<string, number>;
  expected_impact: {
    risk_before_pct: number;
    risk_after_pct: number;
    stab_time_reduction_min: number;
  };
}

export interface PrimaryRecommendation {
  recommendation_id: string;
  status: string;
  actions: ActionItem[];
  risk_before: number;
  risk_after: number;
  stab_time_before_min: number;
  stab_time_after_min: number;
  confidence: number;
  evidence_summary?: string;
  sources?: string[];
  explanation?: GroundedExplanation;
}

export interface LiveTelemetry {
  elapsed_seconds: number;
  current_grade: string;
  target_grade: string;
  basis_weight: number;
  stock_flow: number;
  filler_flow: number;
  steam_pressure: number;
  speed: number;
  moisture: number;
  ash: number;
  caliper: number;
  setpoint_stock_flow: number;
  setpoint_filler_flow: number;
  setpoint_steam_pressure: number;
  setpoint_speed: number;
}

export interface LiveDashboardState {
  live_telemetry: LiveTelemetry;
  quality_state: QualityState;
  risk_assessment: RiskAssessment;
  forecast_trajectory: ForecastTrajectory;
  primary_recommendation: PrimaryRecommendation;
  root_cause_explanation: GroundedExplanation;
}

export interface TransitionMeta {
  transition_id: string;
  machine_id: string;
  source_grade: string;
  target_grade: string;
  start_time: string;
  stable_time?: string;
  stabilization_duration: number;
  maximum_deviation: number;
  is_successful: boolean;
  similarity_score?: number;
}
