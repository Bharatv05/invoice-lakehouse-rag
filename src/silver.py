from pyspark.sql import functions as F

BUSINESS_COLS = ["invoice_id", "vendor_id", "invoice_date", "amount", "tax", "total"]
NUM_COLS = ["amount", "tax", "total"]
DATE_COLS = ["invoice_date"]
DATE_FORMATS = ["yyyy-MM-dd", "dd/MM/yyyy", "dd-MM-yyyy"]


def clean_invoices(df):
    """Remove duplicates and convert text columns to real types."""
    df = df.dropDuplicates(BUSINESS_COLS)
    for c in NUM_COLS:
        df = df.withColumn(c, F.col(c).cast("decimal(12,2)"))
    for d in DATE_COLS:
        df = df.withColumn(d + "_parsed", F.coalesce(*[F.to_date(d, f) for f in DATE_FORMATS]))
    return df


def label_invoices(df):
    """Add reject_reason. An empty string means the row is valid."""
    rules = []
    for c in BUSINESS_COLS:
        if c not in DATE_COLS:
            rules.append(F.when(F.col(c).isNull(), "missing_" + c))
    for c in NUM_COLS:
        rules.append(F.when(F.col(c) < 0, "negative_" + c))
    for d in DATE_COLS:
        rules.append(F.when(F.col(d + "_parsed").isNull(), "bad_" + d))
    rules.append(F.when(F.col("total") != F.col("amount") + F.col("tax"), "wrong_total"))
    return df.withColumn("reject_reason", F.concat_ws(", ", *rules))


def split_invoices(checked):
    """Return (valid, rejected)."""
    valid = (checked.filter(F.col("reject_reason") == "")
             .drop("reject_reason", "invoice_date")
             .withColumnRenamed("invoice_date_parsed", "invoice_date"))
    rejected = checked.filter(F.col("reject_reason") != "")
    return valid, rejected