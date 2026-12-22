# Databricks notebook source
# MAGIC %md
# MAGIC # 02 — Deterministic latest-state model
# MAGIC I use event timestamp and source sequence as the explicit tie-breaker.

# COMMAND ----------
from pyspark.sql import functions as F, Window

dbutils.widgets.text("catalog", "main")
dbutils.widgets.text("schema_name", "retail_bundle_dev")
catalog = dbutils.widgets.get("catalog")
schema = dbutils.widgets.get("schema_name")
bronze = spark.table(f"`{catalog}`.`{schema}`.bronze_order_events")
normalized = bronze.filter(
    F.col("order_id").isNotNull()
    & F.col("customer_id").isNotNull()
    & F.col("event_at").isNotNull()
    & F.col("event_seq").isNotNull()
    & F.col("amount").isNotNull()
    & F.col("status").isin("PLACED", "SHIPPED", "CANCELLED")
)
window = Window.partitionBy("order_id").orderBy(
    F.col("event_at").desc(), F.col("event_seq").desc(), F.col("customer_id").desc())
silver = (normalized.withColumn("rn", F.row_number().over(window))
          .filter("rn = 1").drop("rn", "loaded_at"))
(silver.write.format("delta").mode("overwrite").option("overwriteSchema", "true")
 .saveAsTable(f"`{catalog}`.`{schema}`.silver_current_orders"))
gold = (silver.filter(F.col("status") != "CANCELLED")
        .groupBy("customer_id")
        .agg(F.count("*").alias("order_count"),
             F.sum("amount").alias("net_sales")))
(gold.write.format("delta").mode("overwrite").option("overwriteSchema", "true")
 .saveAsTable(f"`{catalog}`.`{schema}`.gold_customer_sales"))
print(f"Published {silver.count()} current orders")
