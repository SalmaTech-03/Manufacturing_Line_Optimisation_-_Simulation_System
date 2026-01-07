
# Manufacturing Line Optimisation & Simulation System

## Executive Summary
This project implements an end-to-end industrial Digital Twin and Prescriptive Analytics platform. It addresses the complexity of multi-stage manufacturing lines by combining stochastic Discrete Event Simulation (DES), Big Data processing, and dual-stage mathematical optimisation. The system identifies operational bottlenecks, predicts failure impacts, and generates optimal resource allocation plans that maximize throughput while adhering to strict operational safety guardrails.

---

## 1. System Architecture
The platform is built on a decoupled, modular architecture to ensure scalability and production readiness.

### Data Generation Layer (Digital Twin)
*   **Stochastic Engine**: Built using `SimPy` and `NumPy`. It models the manufacturing line as a sequence of discrete events.
*   **Variability Modeling**:
    *   **Processing Times**: Log-normal distribution (to prevent negative values and model right-tailed industrial latency).
    *   **Failure Events**: Poisson arrival process.
    *   **Repair Times (MTTR)**: Exponential distribution.
*   **Data Lake Persistence**: Raw events are streamed into `Parquet` format, simulating high-velocity IoT sensor ingestion.

### Refinery & Persistence Layer
*   **Big Data Refinery**: A `PySpark` processing engine that performs hourly windowed aggregations.
*   **KPI Derivation**: Calculates Overall Equipment Effectiveness (OEE), Mean Time Between Failures (MTBF), and Mean Time To Repair (MTTR).
*   **Data Warehouse**: `PostgreSQL 18` serves as the single source of truth for refined telemetry and historical optimization results.

### Prescriptive Intelligence Layer
*   **Strategic Optimizer**: Utilizes `PuLP` (CBC Solver) for Linear Programming to solve the resource allocation problem.
*   **Tactical Tuner**: Utilizes `Scikit-Optimize` for Bayesian Optimization (Gaussian Processes) to find optimal part arrival intervals and buffer sizes.
*   **Governance**: Hard-coded 85% utilization guardrails prevent machine burnout and cascading failures.

---

## 2. Technical Stack
| Component | Technology | Rationale |
| :--- | :--- | :--- |
| **Simulation** | SimPy / NumPy | Discrete event modeling of stochastic queues and machine states. |
| **Data Processing** | PySpark | Horizontal scalability for processing millions of IoT events. |
| **Optimization** | PuLP / Scikit-Optimize | Combining Linear Programming (constraints) with Bayesian (black-box) optimization. |
| **Database** | PostgreSQL 18 | ACID-compliant relational storage for BI and API consumption. |
| **API / Serving** | FastAPI / Uvicorn | High-performance asynchronous interface for real-time decision support. |
| **Tracking** | MLflow | Experiment versioning, metric logging, and decision rationale persistence. |
| **Deployment** | Docker / Databricks | Containerized workflows and cloud-native job orchestration. |
| **Visualization** | Tableau Desktop | Executive-level dashboards for bottleneck and stability analysis. |

---

## 3. Mathematical Methodology

### Optimization Objective Function
The Linear Programming model seeks to minimize total Operational Expenditure (OpEx) while satisfying a non-negotiable Throughput target:
$$\min \sum_{i \in Machines} (Hours_i \times Cost_i)$$
Subject to:
*   $\sum (Hours_i \times OEE_i) \geq Throughput_{Target}$
*   $Hours_i \leq 24 \times 0.85$ (Utilization Guardrail)
*   $Hours_i \geq 0$

### Bayesian Optimization (Exploration-Exploitation)
The system treats the simulation as a black-box function $f(x)$. It uses the **Expected Improvement (EI)** acquisition function to navigate the parameter space of part arrival rates, balancing the exploration of new configurations with the exploitation of known efficient settings.

---

## 4. Implementation Workflow
The entire pipeline is orchestrated via a `Makefile` to ensure idempotency and ease of use.

1.  **Environment Setup**: `make install` to configure Python 3.10 dependencies.
2.  **Infrastructure**: `docker-compose up` to launch MLflow and local Spark clusters.
3.  **Data Generation**: `python data/synthetic_gen.py` to simulate 60 days of factory operations (>45,000 events).
4.  **Refinery**: `python scripts/spark_processor.py` to push aggregated KPIs to PostgreSQL.
5.  **Optimization**: `python core/optimization/solver.py` to generate the recommended production plan.
6.  **Performance Audit**: `python scripts/generate_final_report.py` to calculate ROI and stability metrics.

---

## 5. Validated Business Impact
The system underwent a high-stress performance audit (7-day horizon, 30% demand surge). The following results were mathematically derived from the raw simulation output:

*   **Throughput Improvement**: **+13.4%** (Achieved by reallocating hours to high-OEE machines).
*   **OpEx Cost Reduction**: **-14.4%** (Achieved by eliminating idle runtime on low-efficiency units).
*   **SLA Violation Reduction**: **-75.0%** (System remained robust under simulated machine failure spikes).
*   **System Stability**: **-29.3% Variance Reduction** in hourly throughput (Measured via Coefficient of Variation).

---

## 6. Operational Maturity & Governance
*   **Machine M1 Strategy**: Prioritized as the performance anchor.
*   **Machine M2/M3 Strategy**: Utilized as surge/redundancy capacity to mitigate downtime risks.
*   **Explainability**: Every optimization decision is logged to `MLflow` with an associated `decision_rationale.json` detailing active constraints and slack variables.
*   **CI/CD**: GitHub Actions pipeline automates unit testing and Docker image builds on every commit.

---
