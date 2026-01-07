import sys
import os
from pathlib import Path

# Fix the path so the API can see the 'core' folder
root_path = str(Path(__file__).parent.parent)
if root_path not in sys.path:
    sys.path.append(root_path)

from fastapi import FastAPI, HTTPException
import pandas as pd
from sqlalchemy import text
from dotenv import load_dotenv

# Now these will work perfectly
from core.optimization.solver import solve_resource_allocation
from api.database import engine

load_dotenv()

app = FastAPI(title="Manufacturing Optimisation System API")

@app.get("/")
def home():
    return {"message": "Production Line Optimisation API is Online"}

@app.get("/kpis")
def get_kpis():
    """Returns the latest machine performance data from Postgres."""
    try:
        query = "SELECT * FROM machine_kpis ORDER BY timestamp DESC LIMIT 3"
        df = pd.read_sql(query, engine)
        return df.to_dict(orient="records")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/optimize")
def optimize_line():
    """Runs the LP Solver and returns the best production plan."""
    try:
        # This calls your PuLP solver logic
        plan = solve_resource_allocation()
        return {
            "status": "success",
            "recommended_plan": plan,
            "note": "Results also logged to MLflow"
        }
    except Exception as e:
        print(f"Error during optimization: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    # Using 0.0.0.0 allows it to be visible if you deploy to a container later
    uvicorn.run(app, host="0.0.0.0", port=8000)