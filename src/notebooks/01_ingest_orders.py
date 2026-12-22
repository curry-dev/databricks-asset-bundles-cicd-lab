# Databricks notebook source
# MAGIC %md
# MAGIC # 01 — Ingest event files into Bronze
# MAGIC I retain raw order events and batch metadata for replayability.

# COMMAND ----------
from pyspark.sql import functions as F, types as T

dbutils.widgets.text("catalog", "main")
dbutils.widgets.text("schema_name", "retail_bundle_dev")
dbutils.widgets.text("input_path", "")
catalog = dbutils.widgets.get("catalog")
schema = dbutils.widgets.get("schema_name")
source_path = dbutils.widgets.get("input_path")
assert source_path, "Set input_path to an uploaded CSV or folder"

spark.sql(f"CREATE SCHEMA IF NOT EXISTS `{catalog}`.`{schema}`")
layout = T.StructType([
    T.StructField("order_id", T.StringType()),
    T.StructField("customer_id", T.StringType()),
    T.StructField("status", T.StringType()),
    T.StructField("amount", T.DecimalType(12, 2)),
    T.StructField("event_at", T.TimestampType()),
    T.StructField("event_seq", T.IntegerType()),
])
events = (spark.read.option("header", True)
          .option("timestampFormat", "yyyy-MM-dd HH:mm:ss")
          .schema(layout).csv(source_path))
# For the lab's small snapshots I overwrite Bronze on each run. This is
# deliberate, not an incremental production ingestion pattern.
(events.withColumn("loaded_at", F.current_timestamp())
 .write.format("delta").mode("overwrite")
 .option("overwriteSchema", "true")
 .saveAsTable(f"`{catalog}`.`{schema}`.bronze_order_events"))
print(f"Loaded {events.count()} events from {source_path}")
