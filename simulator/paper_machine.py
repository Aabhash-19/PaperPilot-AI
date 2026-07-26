import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
import datetime

@dataclass
class GradeRecipe:
    grade_id: str
    target_basis_weight: float  # GSM
    target_speed: float         # m/min
    target_stock_flow: float    # L/min
    target_filler_flow: float   # L/min
    target_steam_pressure: float# bar
    target_moisture: float      # %
    target_ash: float           # %
    target_caliper: float       # um
    
    # Safe Recipe Limits
    min_basis_weight: float
    max_basis_weight: float
    min_stock_flow: float
    max_stock_flow: float
    min_speed: float
    max_speed: float
    min_steam_pressure: float
    max_steam_pressure: float
    min_filler_flow: float
    max_filler_flow: float

# Default Grade Recipes based on paper manufacturing standards
DEFAULT_RECIPES: Dict[str, GradeRecipe] = {
    "Grade_60GSM": GradeRecipe(
        grade_id="Grade_60GSM",
        target_basis_weight=60.0,
        target_speed=850.0,
        target_stock_flow=50.0,
        target_filler_flow=4.5,
        target_steam_pressure=3.2,
        target_moisture=6.5,
        target_ash=8.0,
        target_caliper=85.0,
        min_basis_weight=58.5, # ±2.5% quality specification limit
        max_basis_weight=61.5,
        min_stock_flow=40.0,
        max_stock_flow=65.0,
        min_speed=700.0,
        max_speed=950.0,
        min_steam_pressure=2.5,
        max_steam_pressure=4.2,
        min_filler_flow=3.0,
        max_filler_flow=7.0
    ),
    "Grade_80GSM": GradeRecipe(
        grade_id="Grade_80GSM",
        target_basis_weight=80.0,
        target_speed=780.0,
        target_stock_flow=62.5,
        target_filler_flow=6.0,
        target_steam_pressure=4.2,
        target_moisture=7.0,
        target_ash=10.0,
        target_caliper=110.0,
        min_basis_weight=78.0, # ±2.5% quality specification limit (78.0 to 82.0)
        max_basis_weight=82.0,
        min_stock_flow=50.0,
        max_stock_flow=75.0,
        min_speed=650.0,
        max_speed=880.0,
        min_steam_pressure=3.2,
        max_steam_pressure=5.2,
        min_filler_flow=4.0,
        max_filler_flow=9.0
    ),
    "Grade_100GSM": GradeRecipe(
        grade_id="Grade_100GSM",
        target_basis_weight=100.0,
        target_speed=700.0,
        target_stock_flow=76.0,
        target_filler_flow=7.5,
        target_steam_pressure=4.8,
        target_moisture=7.2,
        target_ash=12.0,
        target_caliper=140.0,
        min_basis_weight=97.5, # ±2.5% quality specification limit
        max_basis_weight=102.5,
        min_stock_flow=62.0,
        max_stock_flow=90.0,
        min_speed=580.0,
        max_speed=800.0,
        min_steam_pressure=3.8,
        max_steam_pressure=5.8,
        min_filler_flow=5.0,
        max_filler_flow=11.0
    )
}

class PaperMachineSimulator:
    """
    Industrial Paper Machine Dynamic Simulator for Grade Changes.
    Simulates physical lag dynamics, transport delays, moisture/drying coupling,
    and sensor noise during paper grade transitions.
    """
    def __init__(self, recipes: Optional[Dict[str, GradeRecipe]] = None):
        self.recipes = recipes or DEFAULT_RECIPES
        self.current_grade = "Grade_60GSM"
        self.target_grade = "Grade_60GSM"
        
        # State Setpoints
        recipe = self.recipes[self.current_grade]
        self.setpoint_stock_flow = recipe.target_stock_flow
        self.setpoint_filler_flow = recipe.target_filler_flow
        self.setpoint_steam_pressure = recipe.target_steam_pressure
        self.setpoint_speed = recipe.target_speed
        
        # Actual Actuator Internal State (First-order dynamic response with lag)
        self.act_stock_flow = self.setpoint_stock_flow
        self.act_filler_flow = self.setpoint_filler_flow
        self.act_steam_pressure = self.setpoint_steam_pressure
        self.act_speed = self.setpoint_speed
        
        # Quality Sensor Outputs
        self.basis_weight = recipe.target_basis_weight
        self.moisture = recipe.target_moisture
        self.ash = recipe.target_ash
        self.caliper = recipe.target_caliper
        
        # Simulation Time State
        self.step_seconds = 5 # 5-second sampling interval
        self.elapsed_transition_time = 0.0
        self.is_in_transition = False
        
        # Historical buffer for transport delays
        self.stock_flow_history: List[float] = [self.setpoint_stock_flow] * 12 # 60s delay buffer
        self.steam_history: List[float] = [self.setpoint_steam_pressure] * 12

    def start_grade_transition(self, target_grade_id: str):
        if target_grade_id not in self.recipes:
            raise ValueError(f"Unknown target grade: {target_grade_id}")
        self.target_grade = target_grade_id
        target_recipe = self.recipes[target_grade_id]
        
        # Update setpoints to target recipe defaults
        self.setpoint_stock_flow = target_recipe.target_stock_flow
        self.setpoint_filler_flow = target_recipe.target_filler_flow
        self.setpoint_steam_pressure = target_recipe.target_steam_pressure
        self.setpoint_speed = target_recipe.target_speed
        
        self.elapsed_transition_time = 0.0
        self.is_in_transition = True

    def apply_operator_setpoint(self, variable: str, new_value: float):
        """Apply an operator setpoint override during transition."""
        if variable == "stock_flow":
            self.setpoint_stock_flow = new_value
        elif variable == "filler_flow":
            self.setpoint_filler_flow = new_value
        elif variable == "steam_pressure":
            self.setpoint_steam_pressure = new_value
        elif variable == "speed":
            self.setpoint_speed = new_value

    def step(self, noise_std: float = 0.1) -> Dict[str, Any]:
        """
        Executes one 5-second simulation step updating physical dynamics & quality outputs.
        """
        # 1. Update Actuator Dynamics (First order lag: dy/dt = (u - y)/tau)
        tau_speed = 15.0       # Machine speed responds quickly (15s time constant)
        tau_stock = 25.0       # Stock valve response delay (25s time constant)
        tau_filler = 20.0      # Filler valve delay
        tau_steam = 45.0       # Steam thermal inertia (slow 45s lag)
        
        dt = self.step_seconds
        
        self.act_speed += (self.setpoint_speed - self.act_speed) * (1 - np.exp(-dt / tau_speed))
        self.act_stock_flow += (self.setpoint_stock_flow - self.act_stock_flow) * (1 - np.exp(-dt / tau_stock))
        self.act_filler_flow += (self.setpoint_filler_flow - self.act_filler_flow) * (1 - np.exp(-dt / tau_filler))
        self.act_steam_pressure += (self.setpoint_steam_pressure - self.act_steam_pressure) * (1 - np.exp(-dt / tau_steam))
        
        # Buffer historical values for transport delay (Sheet travels from headbox to scanner ~ 15-20 sec)
        self.stock_flow_history.append(self.act_stock_flow)
        self.stock_flow_history.pop(0)
        effective_stock_flow = self.stock_flow_history[-4] # 20 second delay
        
        self.steam_history.append(self.act_steam_pressure)
        self.steam_history.pop(0)
        effective_steam = self.steam_history[-6] # 30 second thermal delay
        
        # 2. Physics Equation for Basis Weight (GSM):
        # Basis Weight ≈ (Stock Flow * Consistency Constant) / Machine Speed + Filler contribution
        # Baseline ratio: at 60 GSM, 50 L/min / 850 m/min = 0.05882. Constant K = 60 / 0.05882 = 1020.0
        K_bw = 1020.0
        calculated_bw = (effective_stock_flow / max(self.act_speed, 100.0)) * K_bw + (self.act_filler_flow * 0.4)
        
        # Add random sensor noise
        self.basis_weight = float(calculated_bw + np.random.normal(0, noise_std * 0.15))
        
        # Moisture dynamics (coupled with steam drying & sheet thickness)
        # Higher steam reduces moisture; higher basis weight increases moisture demand
        target_rec = self.recipes[self.target_grade]
        calculated_moisture = target_rec.target_moisture + (self.basis_weight - target_rec.target_basis_weight) * 0.08 - (effective_steam - target_rec.target_steam_pressure) * 0.6
        self.moisture = float(max(2.0, min(12.0, calculated_moisture + np.random.normal(0, 0.05))))
        
        # Ash content (driven by filler flow / stock flow ratio)
        self.ash = float(target_rec.target_ash + (self.act_filler_flow - target_rec.target_filler_flow) * 1.2 + np.random.normal(0, 0.05))
        
        # Caliper (microns) proportional to basis weight
        self.caliper = float(self.basis_weight * 1.4 + np.random.normal(0, 0.2))
        
        if self.is_in_transition:
            self.elapsed_transition_time += dt
            
            # Check if transition has stabilized within ±2.5% of target basis weight
            dev = abs(self.basis_weight - target_rec.target_basis_weight) / target_rec.target_basis_weight
            if dev <= 0.025 and self.elapsed_transition_time > 60.0:
                # Continuous stability check
                pass # Can be marked complete after 300s of continuous stability

        return {
            "elapsed_seconds": self.elapsed_transition_time,
            "current_grade": self.current_grade,
            "target_grade": self.target_grade,
            "basis_weight": round(self.basis_weight, 2),
            "stock_flow": round(self.act_stock_flow, 2),
            "filler_flow": round(self.act_filler_flow, 2),
            "steam_pressure": round(self.act_steam_pressure, 2),
            "speed": round(self.act_speed, 2),
            "moisture": round(self.moisture, 2),
            "ash": round(self.ash, 2),
            "caliper": round(self.caliper, 2),
            "setpoint_stock_flow": round(self.setpoint_stock_flow, 2),
            "setpoint_filler_flow": round(self.setpoint_filler_flow, 2),
            "setpoint_steam_pressure": round(self.setpoint_steam_pressure, 2),
            "setpoint_speed": round(self.setpoint_speed, 2),
        }

    def generate_transition_dataset(
        self,
        num_transitions: int = 50,
        random_seed: int = 42
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Generates realistic historical grade transition dataset with continuous sensor readings 
        and transition metadata for model training and similarity retrieval.
        """
        np.random.seed(random_seed)
        transitions_meta = []
        readings_list = []
        
        start_timestamp = datetime.datetime.now() - datetime.timedelta(days=30)
        current_time = start_timestamp
        
        grade_keys = list(self.recipes.keys())
        
        for t_idx in range(1, num_transitions + 1):
            source_g = grade_keys[(t_idx - 1) % len(grade_keys)]
            target_g = grade_keys[t_idx % len(grade_keys)]
            if source_g == target_g:
                target_g = grade_keys[(t_idx + 1) % len(grade_keys)]
                
            self.current_grade = source_g
            source_rec = self.recipes[source_g]
            target_rec = self.recipes[target_g]
            
            # Reset initial steady state
            self.setpoint_stock_flow = source_rec.target_stock_flow
            self.setpoint_filler_flow = source_rec.target_filler_flow
            self.setpoint_steam_pressure = source_rec.target_steam_pressure
            self.setpoint_speed = source_rec.target_speed
            self.act_stock_flow = source_rec.target_stock_flow
            self.act_filler_flow = source_rec.target_filler_flow
            self.act_steam_pressure = source_rec.target_steam_pressure
            self.act_speed = source_rec.target_speed
            self.basis_weight = source_rec.target_basis_weight
            self.stock_flow_history = [source_rec.target_stock_flow] * 12
            self.steam_history = [source_rec.target_steam_pressure] * 12
            
            transition_id = f"TR_{t_idx:04d}"
            transition_start_time = current_time
            
            # Decide if this transition is a "successful smooth transition" or "unstable off-spec transition"
            # 70% successful, 30% off-spec lag issue
            is_successful = (np.random.rand() > 0.3)
            
            # Simulate pre-transition baseline (2 minutes = 24 steps of 5s)
            for _ in range(24):
                step_data = self.step(noise_std=0.1)
                readings_list.append({
                    "transition_id": transition_id,
                    "timestamp": current_time.isoformat(),
                    **step_data
                })
                current_time += datetime.timedelta(seconds=5)
                
            # Trigger transition
            self.start_grade_transition(target_g)
            
            # If unsuccessful, simulate a stock flow response lag disturbance
            stock_lag_factor = 1.0 if is_successful else 0.45
            
            # Transition steps (lasts up to 10 minutes = 120 steps)
            max_steps = 120
            stable_step_count = 0
            stable_time_sec = None
            max_dev = 0.0
            
            for step_i in range(max_steps):
                # If lag issue, slow down setpoint stock flow progression
                if not is_successful and step_i < 40:
                    self.act_stock_flow = source_rec.target_stock_flow + (target_rec.target_stock_flow - source_rec.target_stock_flow) * (step_i / 40.0) * stock_lag_factor
                
                step_data = self.step(noise_std=0.15)
                
                # Calculate current deviation from target
                dev_pct = abs(step_data["basis_weight"] - target_rec.target_basis_weight) / target_rec.target_basis_weight
                max_dev = max(max_dev, dev_pct)
                
                if dev_pct <= 0.025:
                    stable_step_count += 1
                    if stable_step_count >= 12 and stable_time_sec is None: # 60 seconds continuously stable
                        stable_time_sec = (step_i + 1) * 5
                else:
                    stable_step_count = 0
                    
                readings_list.append({
                    "transition_id": transition_id,
                    "timestamp": current_time.isoformat(),
                    **step_data
                })
                current_time += datetime.timedelta(seconds=5)
                
            if stable_time_sec is None:
                stable_time_sec = max_steps * 5
                
            transitions_meta.append({
                "transition_id": transition_id,
                "machine_id": "PM-01",
                "source_grade": source_g,
                "target_grade": target_g,
                "start_time": transition_start_time.isoformat(),
                "stable_time": (transition_start_time + datetime.timedelta(seconds=stable_time_sec)).isoformat(),
                "stabilization_duration": stable_time_sec,
                "maximum_deviation": round(max_dev, 4),
                "is_successful": is_successful
            })
            
            # Buffer gap between transitions (5 minutes)
            current_time += datetime.timedelta(minutes=5)
            
        df_transitions = pd.DataFrame(transitions_meta)
        df_readings = pd.DataFrame(readings_list)
        return df_transitions, df_readings

if __name__ == "__main__":
    import os
    os.makedirs("data", exist_ok=True)
    sim = PaperMachineSimulator()
    print("Generating synthetic historical paper machine transition dataset...")
    df_trans, df_reads = sim.generate_transition_dataset(num_transitions=40)
    df_trans.to_csv("data/historical_transitions.csv", index=False)
    df_reads.to_csv("data/sensor_readings.csv", index=False)
    print(f"Generated {len(df_trans)} transitions and {len(df_reads)} sensor readings successfully.")
