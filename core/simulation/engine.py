import simpy
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

class ManufacturingLine:
    def __init__(self, env, machine_configs):
        self.env = env
        self.machine_configs = machine_configs
        self.resources = {
            m['id']: simpy.Resource(env, capacity=1) for m in machine_configs
        }
        self.event_logs = []

    def log_event(self, machine_id, part_id, event_type, duration):
        """Records actions with high-precision timestamps."""
        self.event_logs.append({
            # The starting date is fixed to 2025-01-01 for consistent analysis
            "timestamp": datetime(2025, 1, 1) + timedelta(minutes=self.env.now),
            "machine_id": machine_id,
            "part_id": part_id,
            "event_type": event_type,
            "duration": round(duration, 3),
            "sim_time": self.env.now # Added for easy warm-up filtering
        })

    def machine_process(self, machine_cfg, part_id):
        m_id = machine_cfg['id']
        
        #  GUARDRAIL CHECK (Optional but Senior) 
        # If failure probability is too high, we could trigger a safety shutdown log here
        
        with self.resources[m_id].request() as request:
            start_wait = self.env.now
            yield request 
            wait_time = self.env.now - start_wait
            
            # Log queue wait time (Metric for Stability/Bottleneck analysis)
            if wait_time > 0:
                self.log_event(m_id, part_id, "WAITING", wait_time)

            # 1. Stochastic Processing
            proc_time = np.random.lognormal(
                mean=np.log(machine_cfg['process_time_mean']), 
                sigma=machine_cfg['process_time_sigma']
            )
            
            # 2. Reliability Logic (Breakdowns)
            if random.random() < machine_cfg['failure_prob']:
                repair_time = np.random.exponential(machine_cfg['repair_time_mean'])
                self.log_event(m_id, part_id, "FAILURE", repair_time)
                yield self.env.timeout(repair_time)
            
            # 3. Execution
            yield self.env.timeout(proc_time)
            self.log_event(m_id, part_id, "COMPLETED", proc_time)

    def part_generator(self, arrival_interval):
        part_id = 0
        while True:
            yield self.env.timeout(np.random.exponential(arrival_interval))
            part_id += 1
            self.env.process(self.run_part_through_line(part_id))

    def run_part_through_line(self, part_id):
        for m_cfg in self.machine_configs:
            yield self.env.process(self.machine_process(m_cfg, part_id))

# --- WRAPPER WITH WARM-UP LOGIC ---
def run_production_simulation(runtime_minutes, configs, warmup_minutes=1440):
    """
    runtime_minutes: The duration we actually care about (e.g., 30 days)
    warmup_minutes: Time allowed for the 'pipes' to fill before taking measurements.
    """
    env = simpy.Environment()
    line = ManufacturingLine(env, configs)
    
    # Parts arrival logic
    env.process(line.part_generator(arrival_interval=5.0))
    
    # Run simulation for (Warmup + Actual Runtime)
    total_run_time = runtime_minutes + warmup_minutes
    print(f"Running simulation: {warmup_minutes}min warmup + {runtime_minutes}min analysis...")
    env.run(until=total_run_time)
    
    # Convert to DataFrame
    full_df = pd.DataFrame(line.event_logs)
    # Filter out warm-up period
    df_steady_state = full_df[full_df['sim_time'] >= warmup_minutes].copy()
    
    # Drop sim_time before returning
    return df_steady_state.drop(columns=['sim_time'])