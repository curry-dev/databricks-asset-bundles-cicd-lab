# Databricks notebook source
# MAGIC %md
# MAGIC # 03 — Blocking quality checks
# MAGIC The Job should fail rather than publish a misleading result.

# COMMAND ----------
from pyspark.sql import functions as F

dbutils.widgets.text("catalog", "main")
dbutils.widgets.text("schema_name", "retail_bundle_dev")
catalog = dbutils.widgets.get("catalog")
schema = dbutils.widgets.get("schema_name")
orders = spark.table(f"`{catalog}`.`{schema}`.silver_current_orders")
sales = spark.table(f"`{catalog}`.`{schema}`.gold_customer_sales")
assert orders.filter("order_id IS NULL").count() == 0, "Null order IDs"
assert orders.count() == orders.select("order_id").distinct().count(), "Duplicate current orders"
assert sales.filter("net_sales < 0").count() == 0, "Negative customer totals"
source_total = (orders.filter("status != 'CANCELLED'")
                .agg(F.sum("amount").alias("total")).first()["total"])
target_total = sales.agg(F.sum("net_sales").alias("total")).first()["total"]
assert source_total == target_total, f"Totals differ: {source_total} vs {target_total}"
print(f"Quality checks passed; non-cancelled sales total: {target_total}")
