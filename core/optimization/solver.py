import pandas as pd
from pulp import LpMaximize, LpProblem, LpVariable, lpSum, value
import os
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from dotenv import load_dotenv
import mlflow
import json

load_dotenv()

def get_db_connection():
    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv('DB_USER'),
        password=os.getenv('DB_PASS'),
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT'),
        database=os.getenv('DB_NAME'),
    )
    return create_engine(connection_url, connect_args={"host": os.getenv('DB_HOST')})

def solve_resource_allocation(budget=1200):
    mlflow.set_tracking_uri("http://localhost:5000")
    mlflow.set_experiment("Manufacturing_Optimization")

    # 'nested=True' allows this to be called by other scripts
    with mlflow.start_run(run_name="Optimized_With_Guardrails", nested=True):
        # 1. Pull Data
        engine = get_db_connection()
        query = "SELECT machine_id, oee FROM machine_kpis ORDER BY timestamp DESC LIMIT 3"
        kpi_df = pd.read_sql(query, engine)
        
        if kpi_df.empty: return None

        # --- NON-NEGOTIABLE 1: GUARDRAILS & SAFETY BOUNDS ---
        MAX_UTILIZATION = 0.85  # Guardrail: Never exceed 85% load to prevent burn-out
        SLA_FLOOR = 650         # Guardrail: Minimum throughput to satisfy existing contracts
        costs = {"M1": 45, "M2": 75, "M3": 30}

        # 2. Define Problem
        prob = LpProblem("Safe_Factory_Optimization", LpMaximize)

        # Variables with Upper Bound Guardrails
        run_hours = {m: LpVariable(f"hours_{m}", lowBound=0, upBound=24 * MAX_UTILIZATION) for m in costs.keys()}

        # Objective: Maximize Throughput
        prob += lpSum([run_hours[row['machine_id']] * row['oee'] for _, row in kpi_df.iterrows()])

        # Constraints
        prob += lpSum([run_hours[m] * costs[m] for m in costs.keys()]) <= budget, "Budget_Constraint"
        prob += lpSum([run_hours[row['machine_id']] * row['oee'] for _, row in kpi_df.iterrows()]) >= SLA_FLOOR, "SLA_Safety_Constraint"

        # 3. Solve
        prob.solve()

        # --- NON-NEGOTIABLE 4: LOG DECISIONS (EXPLAINABILITY) ---
        results = {m: run_hours[m].varValue for m in costs.keys()}
        
        # Determine which constraint was the "Bottleneck"
        active_constraints = []
        if prob.constraints["Budget_Constraint"].slack == 0:
            active_constraints.append("Budget Limited")
        
        decision_rationale = {
            "status": "Optimal" if prob.status == 1 else "Infeasible",
            "active_constraints": active_constraints,
            "guardrails_applied": {"max_utilization": MAX_UTILIZATION, "sla_floor": SLA_FLOOR},
            "budget_slack": float(prob.constraints["Budget_Constraint"].slack)
        }

        # Log to MLflow
        mlflow.log_dict(decision_rationale, "decision_rationale.json")
        mlflow.log_param("utilization_cap", MAX_UTILIZATION)
        mlflow.log_metric("optimized_throughput_score", value(prob.objective))

        print(f"Optimized Plan with Guardrails: {results}")
        return results