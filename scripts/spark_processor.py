import os
import sys
os.environ['HADOOP_HOME'] = "C:/hadoop"

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window
from dotenv import load_dotenv

load_dotenv()

def process_manufacturing_data():
    spark = SparkSession.builder \
        .appName("IndustrialRefineryV3") \
        .config("spark.jars.packages", "org.postgresql:postgresql:42.7.1") \
        .master("local[*]") \
        .getOrCreate()

    print(" Starting Corporate-Grade Refinery...")

    input_path = "data/raw/factory_logs_v1.parquet"
    df = spark.read.parquet(input_path)

    # Create hour buckets
    df_hour = df.withColumn("hour", F.date_trunc("hour", F.col("timestamp")))

    # 1. Calculate DOWNTIME and FAILURES (for MTTR and MTBF)
    failure_stats = df_hour.filter(F.col("event_type") == "FAILURE") \
        .groupBy("hour", "machine_id") \
        .agg(
            F.sum("duration").alias("total_downtime"),
            F.count("event_type").alias("failure_count")
        )

    # 2. Calculate THROUGHPUT and WAITING (for OEE and Bottlenecks)
    prod_stats = df_hour.groupBy("hour", "machine_id") \
        .agg(
            F.count(F.when(F.col("event_type") == "COMPLETED", 1)).alias("units_produced"),
            F.avg(F.when(F.col("event_type") == "WAITING", F.col("duration"))).alias("avg_wait_time")
        )

    # 3. JOIN AND APPLY INDUSTRIAL FORMULAS
    refined_df = prod_stats.join(failure_stats, ["hour", "machine_id"], "left").fillna(0)

    # --- FORMULA: OEE (Availability * Performance) ---
    # Theoretical max is 12 units/hour. Availability is (60 - downtime)/60
    refined_df = refined_df.withColumn("availability", (60 - F.col("total_downtime")) / 60) \
        .withColumn("performance", F.col("units_produced") / 12) \
        .withColumn("oee", F.round((F.col("availability") * F.col("performance")) * 100, 2))

    # --- FORMULA: MTBF (Mean Time Between Failures) ---
    # MTBF = Total Up-time / Number of Failures. If failures=0, MTBF=60 (max)
    refined_df = refined_df.withColumn("mtbf", 
        F.when(F.col("failure_count") > 0, (60 - F.col("total_downtime")) / F.col("failure_count"))
        .otherwise(60)
    )

    # --- FORMULA: BOTTLENECK SCORE (Queue Delay) ---
    # Higher wait time = Higher bottleneck. Independent of OEE.
    refined_df = refined_df.withColumn("bottleneck_score", F.round(F.col("avg_wait_time") * 10, 2))

    # 4. FINAL CLEANUP & GUARDRAILS
    final_kpi_df = refined_df.select(
        F.col("hour").alias("timestamp"),
        "machine_id",
        F.when(F.col("oee") > 100, 100).otherwise(F.col("oee")).alias("oee"), # CAP AT 100%
        F.round("total_downtime", 2).alias("mttr"), # Using downtime as MTTR proxy for hourly
        F.round("mtbf", 2).alias("mtbf"),
        "bottleneck_score"
    )

    final_kpi_df.orderBy("timestamp").show(5)

    # 5. Push to Postgres
    db_url = f"jdbc:postgresql://{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
    db_properties = {"user": os.getenv('DB_USER'), "password": os.getenv('DB_PASS'), "driver": "org.postgresql.Driver"}

    final_kpi_df.write.jdbc(url=db_url, table="machine_kpis", mode="overwrite", properties=db_properties)
    print("SUCCESS: Data is now Industrial-Standard.")
    spark.stop()

if __name__ == "__main__":
    process_manufacturing_data()