-- Table for Machine Master Data
CREATE TABLE IF NOT EXISTS machine_config (
    machine_id VARCHAR(50) PRIMARY KEY,
    machine_name VARCHAR(100),
    operating_cost_per_hour FLOAT,
    initial_failure_rate FLOAT
);

-- Table for Spark to push Aggregated KPIs
CREATE TABLE IF NOT EXISTS machine_kpis (
    timestamp TIMESTAMP,
    machine_id VARCHAR(50),
    oee FLOAT,
    mtbf FLOAT,
    mttr FLOAT,
    bottleneck_score FLOAT,
    PRIMARY KEY (timestamp, machine_id)
);

-- Table for Optimization Results (Prescriptive Analytics)
CREATE TABLE IF NOT EXISTS optimization_results (
    run_id VARCHAR(100) PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    optimized_throughput FLOAT,
    cost_reduction_pct FLOAT,
    recommended_labor_allocation JSONB,
    recommended_buffer_sizes JSONB
);

-- Seed Initial Data
INSERT INTO machine_config VALUES ('M1', 'Drill Press', 45.0, 0.02);
INSERT INTO machine_config VALUES ('M2', 'CNC Mill', 75.0, 0.015);
INSERT INTO machine_config VALUES ('M3', 'Assembly Robot', 30.0, 0.01);