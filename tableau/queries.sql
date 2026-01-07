-- View for OEE Heatmap
CREATE OR REPLACE VIEW view_oee_pulses AS
SELECT 
    timestamp, 
    machine_id, 
    oee,
    CASE WHEN oee < 40 THEN 'Critical' WHEN oee < 70 THEN 'Warning' ELSE 'Healthy' END as health_status
FROM machine_kpis;

-- View for Stability Analysis
CREATE OR REPLACE VIEW view_system_stability AS
SELECT 
    timestamp,
    AVG(oee) OVER (ORDER BY timestamp ROWS BETWEEN 5 PRECEDING AND CURRENT ROW) as rolling_oee,
    bottleneck_score
FROM machine_kpis;