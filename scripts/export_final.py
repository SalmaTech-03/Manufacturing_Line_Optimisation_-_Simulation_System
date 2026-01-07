import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
import os
from dotenv import load_dotenv

load_dotenv()

def get_engine():
    # Force the same robust connection that worked before
    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv('DB_USER'),
        password=os.getenv('DB_PASS'),
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT'),
        database=os.getenv('DB_NAME'),
    )
    return create_engine(
        connection_url, 
        connect_args={"host": os.getenv('DB_HOST')}
    )

try:
    engine = get_engine()
    print("Connecting to Database...")
    
    # Pull the high-density data
    query = "SELECT * FROM machine_kpis"
    df = pd.read_sql(query, engine)
    
    if df.empty:
        print(" Database is empty! Run scripts/spark_processor.py first.")
    else:
        # Save to CSV in your root folder
        filename = "DIGITAL_TWIN_DATA.csv"
        df.to_csv(filename, index=False)
        print(f" SUCCESS! File created: {filename}")
        print(" Now upload this file to Julius.ai or ChatGPT.")

except Exception as e:
    print(f" Export Failed: {e}")