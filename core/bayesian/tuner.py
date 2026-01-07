import sys
import os
from pathlib import Path

# Fix the path so the script can see the 'core' folder
root_path = str(Path(__file__).parent.parent.parent)
sys.path.append(root_path)

from skopt import gp_minimize
from skopt.space import Real
import mlflow
from core.simulation.engine import run_production_simulation
import yaml

def optimize_factory_parameters():
    mlflow.set_tracking_uri("http://localhost:5000")
    mlflow.set_experiment("Manufacturing_Optimization")

    with open('config/machine_params.yaml', 'r') as f:
        config = yaml.safe_load(f)

    # Search space: We want to tune the 'arrival_interval' of parts
    # (between 2 minutes and 10 minutes) to find the sweet spot
    space = [Real(2.0, 10.0, name='arrival_interval')]

    def objective(params):
        arrival_rate = params[0]
        # Run a short 2-day simulation to test this parameter
        results = run_production_simulation(runtime_minutes=2880, configs=config['machines'])
        throughput = len(results[results['event_type'] == 'COMPLETED'])
        # We return negative throughput because gp_minimize looks for the minimum
        return -throughput

    print(" Starting Bayesian Optimization (Finding optimal arrival rate)...")
    res = gp_minimize(objective, space, n_calls=10, random_state=42)

    with mlflow.start_run(run_name="Bayesian_Parameter_Tuning"):
        mlflow.log_param("optimal_arrival_interval", res.x[0])
        mlflow.log_metric("max_throughput", -res.fun)
        
    print(f" Best Arrival Interval found: {res.x[0]:.2f} minutes")

if __name__ == "__main__":
    optimize_factory_parameters()