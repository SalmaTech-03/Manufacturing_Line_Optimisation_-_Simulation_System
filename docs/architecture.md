# System Architecture
1. **Simulation (SimPy)**: Models M1-M3 with stochastic failures.
2. **Data Lake**: Stores event logs in Parquet format.
3. **Refinery (PySpark)**: Calculates OEE/MTBF/MTTR using window functions.
4. **Warehouse (PostgreSQL)**: Stores aggregated KPIs and optimization results.
5. **Brain (PuLP/Bayesian)**: Prescriptive analytics for budget allocation.
6. **BI (Tableau)**: Glassmorphic dashboard for plant managers.