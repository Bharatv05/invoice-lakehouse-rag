def build_vendor_spend(spark, invoices, vendors):
    """One row per vendor."""
    invoices.createOrReplaceTempView("invoices")
    vendors.createOrReplaceTempView("vendors")
    return spark.sql("""
        SELECT i.vendor_id,
               v.vendor_name,
               COUNT(*)               AS invoice_count,
               SUM(i.total)           AS total_spend,
               ROUND(AVG(i.total), 2) AS avg_invoice
        FROM invoices i
        LEFT JOIN vendors v ON i.vendor_id = v.vendor_id
        GROUP BY i.vendor_id, v.vendor_name
    """)


def build_monthly_spend(spark, invoices):
    """One row per month, for the whole company."""
    invoices.createOrReplaceTempView("invoices")
    return spark.sql("""
        WITH m AS (
            SELECT TRUNC(invoice_date, 'MM') AS month,
                   COUNT(*)   AS invoice_count,
                   SUM(total) AS total_spend
            FROM invoices
            GROUP BY 1
        )
        SELECT *, total_spend - LAG(total_spend) OVER (ORDER BY month) AS change
        FROM m
    """)


def build_vendor_monthly_spend(spark, invoices):
    """One row per vendor per month, with the change from the previous month."""
    invoices.createOrReplaceTempView("invoices")
    return spark.sql("""
        WITH m AS (
            SELECT vendor_id,
                   TRUNC(invoice_date, 'MM') AS month,
                   COUNT(*)   AS invoice_count,
                   SUM(total) AS total_spend
            FROM invoices
            GROUP BY 1, 2
        )
        SELECT *,
            CASE
                WHEN LAG(month) OVER (PARTITION BY vendor_id ORDER BY month) = ADD_MONTHS(month, -1)
                THEN total_spend - LAG(total_spend) OVER (PARTITION BY vendor_id ORDER BY month)
            END AS change
        FROM m
    """)
