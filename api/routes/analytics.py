from fastapi import APIRouter, HTTPException
import pandas as pd
from api.database import engine

router = APIRouter(prefix="/analytics", tags=["Data"])

@router.get("/latest-kpis")
async def get_kpis():
    query = "SELECT * FROM machine_kpis ORDER BY timestamp DESC LIMIT 3"
    df = pd.read_sql(query, engine)
    if df.empty:
        raise HTTPException(status_code=404, detail="No data found. Run Spark Processor.")
    return df.to_dict(orient="records")