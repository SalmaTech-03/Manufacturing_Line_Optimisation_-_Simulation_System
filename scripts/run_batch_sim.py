import sys
import os
from pathlib import Path
root = str(Path(__file__).parent.parent)
sys.path.append(root)

from data.synthetic_gen import generate_industrial_data
from scripts.spark_processor import process_manufacturing_data
from core.optimization.solver import solve_resource_allocation

def main():
    print(" STARTING AUTOMATED BATCH RUN...")
    
    # 1. Generate Raw Data
    generate_industrial_data()
    
    # 2. Process via PySpark
    process_manufacturing_data()
    
    # 3. Solve Optimization
    solve_resource_allocation()
    
    print(" BATCH RUN SUCCESSFUL. CHECK TABLEAU FOR UPDATES.")

if __name__ == "__main__":
    main()