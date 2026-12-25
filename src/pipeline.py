import os
import sys

from delta import configure_spark_with_delta_pip
from pyspark.sql import SparkSession, functions as F

from src.bronze import ingest_all
from src.generate_data import generate
from src.gold import build_monthly_spend, build_vendor_monthly_spend, build_vendor_spend
from src.silver import clean_invoices, label_invoices, split_invoices


def get_spark():
    builder = (SparkSession.builder
               .appName("invoice-lakehouse")
               .master("local[*]")
               .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
               .config("spark.sql.catalog.spark_catalog",
                       "org.apache.spark.sql.delta.catalog.DeltaCatalog")
               .config("spark.sql.ansi.enabled", "false"))
    return configure_spark_with_delta_pip(builder).getOrCreate()


def check(condition, message):
    if not condition:
        raise ValueError(f"Data quality check failed: {message}")


def total_of(df, column):
    return df.agg(F.sum(column)).first()[0]


def run(raw_dir, lake_dir):
    raw_dir, lake_dir = os.path.abspath(raw_dir), os.path.abspath(lake_dir)
    spark = get_spark()

    def read(table):
        return spark.read.format("delta").load(f"{lake_dir}/{table}")

    def save(df, table):
        df.write.format("delta").mode("overwrite").save(f"{lake_dir}/{table}")

    # Raw -> Bronze
    generate(raw_dir)
    ingest_all(spark, raw_dir, lake_dir)

    # Bronze -> Silver
    checked = label_invoices(clean_invoices(read("bronze/invoices")))
    valid, rejected = split_invoices(checked)
    save(valid, "silver/invoices")
    save(rejected, "silver/invoices_rejected")
    save(read("bronze/vendors")
         .select("vendor_id", F.trim("vendor_name").alias("vendor_name"))
         .dropDuplicates(["vendor_id"]), "silver/vendors")

    invoices, vendors = read("silver/invoices"), read("silver/vendors")
    n_valid, n_rejected = invoices.count(), read("silver/invoices_rejected").count()
    check(checked.count() == n_valid + n_rejected, "rows were lost in Silver")
    print(f"Silver: {n_valid} valid, {n_rejected} rejected")

    # Silver -> Gold
    save(build_vendor_spend(spark, invoices, vendors), "gold/vendor_spend")
    save(build_monthly_spend(spark, invoices), "gold/monthly_spend")
    save(build_vendor_monthly_spend(spark, invoices), "gold/vendor_monthly_spend")

    silver_total = total_of(invoices, "total")
    for table in ["vendor_spend", "monthly_spend", "vendor_monthly_spend"]:
        gold = read(f"gold/{table}")
        check(total_of(gold, "total_spend") == silver_total, f"{table} does not match Silver")
        print(f"Gold: {table} has {gold.count()} rows")

    print(f"Reconciled: {silver_total}")
    spark.stop()


if __name__ == "__main__":
    raw = sys.argv[1] if len(sys.argv) > 1 else "data/raw"
    lake = sys.argv[2] if len(sys.argv) > 2 else "data/lakehouse"
    run(raw, lake)
