import os

from pyspark.sql import functions as F


def ingest_all(spark, raw_dir, lake_dir):
    """Load every raw CSV into a Bronze Delta table, unchanged."""
    raw_dir = os.path.abspath(raw_dir)
    for file in sorted(os.listdir(raw_dir)):
        if not file.endswith(".csv"):
            continue
        table = os.path.splitext(file)[0]
        df = (spark.read.option("header", True).csv(f"{raw_dir}/{file}")
              .withColumn("_ingested_at", F.current_timestamp())
              .withColumn("_source_file", F.input_file_name()))
        df.write.format("delta").mode("overwrite").save(f"{lake_dir}/bronze/{table}")
        print(f"Bronze: loaded {table}")
