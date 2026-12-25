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
