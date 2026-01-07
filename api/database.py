import os
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from dotenv import load_dotenv

# Load variables from .env
load_dotenv()

def get_engine():
    # Build a formal URL object - this is safer for Windows
    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv('DB_USER'),
        password=os.getenv('DB_PASS'),
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT'),
        database=os.getenv('DB_NAME'),
    )
    
    # The 'host' parameter in connect_args forces TCP instead of Sockets
    return create_engine(
        connection_url, 
        connect_args={"host": os.getenv('DB_HOST')}
    )

engine = get_engine()

def test_connection():
    print(f"--- Attempting to connect to {os.getenv('DB_HOST')} ---")
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT current_database(), version();"))
            row = result.fetchone()
            print(f"\n SUCCESS!")
            print(f" Connected to: {row[0]}")
            print(f" PostgreSQL Version: {row[1]}")
    except Exception as e:
        print(f"\n STILL FAILING!")
        print(f"Error Message: {e}")
        print("\n ACTION PLAN:")
        print("1. Open pgAdmin 4 and make sure you can see 'manufacturing_db'.")
        print("2. Search Windows for 'Services', find 'postgresql-x64-18' and click 'Restart'.")

if __name__ == "__main__":
    test_connection()