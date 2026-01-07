import yaml
import os
import sys
from pathlib import Path

# Add project root to path so we can import 'core'
sys.path.append(str(Path(__file__).parent.parent))

from core.simulation.engine import run_production_simulation

def generate_industrial_data():
    # 1. Load configuration from YAML
    config_path = 'config/machine_params.yaml'
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    # 2. Run simulation
    # To get ~1 Million events, we simulate 60 days of 24/7 production
    # 60 days * 24 hours * 60 minutes = 86,400 minutes
    runtime = 86400 
    
    df_events = run_production_simulation(
        runtime_minutes=runtime, 
        configs=config['machines']
    )
    
    # 3. Create 'data/raw' folder if it doesn't exist
    output_dir = "data/raw"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 4. Save to Parquet (Big Data format)
    file_path = os.path.join(output_dir, "factory_logs_v1.parquet")
    df_events.to_parquet(file_path, engine='pyarrow', index=False, coerce_timestamps='us', allow_truncated_timestamps=True)
    
    print("-" * 30)
    print(f" DATA GENERATION COMPLETE")
    print(f" Total Events Captured: {len(df_events):,}")
    print(f" Saved to: {file_path}")
    print("-" * 30)

if __name__ == "__main__":
    generate_industrial_data()