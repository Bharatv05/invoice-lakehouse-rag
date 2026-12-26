import os
import sys

import pandas as pd

from src.pipeline import get_spark

TABLES = ["vendor_spend", "monthly_spend", "vendor_monthly_spend"]


def export(lake_dir, out_dir):
    """Save each Gold table as a CSV that works without Spark."""
    os.makedirs(out_dir, exist_ok=True)
    spark = get_spark()
    for table in TABLES:
        df = spark.read.format("delta").load(f"{lake_dir}/gold/{table}")
        rows = [r.asDict() for r in df.orderBy(*df.columns[:2]).collect()]
        pd.DataFrame(rows).to_csv(f"{out_dir}/{table}.csv", index=False)
        print(f"Exported {table}: {len(rows)} rows")
    spark.stop()


if __name__ == "__main__":
    export(sys.argv[1], sys.argv[2])
