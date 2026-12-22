# Databricks notebook source
# Separate Lakeflow Declarative Pipelines exercise. Not called by the Job.
from pyspark import pipelines as dp
from pyspark.sql import functions as F

@dp.materialized_view(name="current_order_quality_metrics")
def current_order_quality_metrics():
    # Pipeline users must grant access to the Job's Silver table.
    # The environment-specific source is configured during workspace deployment.
    source = spark.conf.get("retail.source_table")
    return (spark.read.table(source)
            .groupBy("status")
            .agg(F.count("*").alias("records"), F.sum("amount").alias("amount_total")))
