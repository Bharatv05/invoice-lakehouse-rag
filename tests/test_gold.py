from datetime import date
from src.gold import build_vendor_monthly_spend


def test_change_compares_same_vendor_and_previous_month(spark):
    # 1. Make data
    invoices = spark.createDataFrame([
        ("V001", date(2026, 1, 10), 100.0),
        ("V001", date(2026, 2, 10), 150.0),
        ("V002", date(2026, 1, 10), 900.0),
        ("V002", date(2026, 3, 10), 500.0),
    ], ["vendor_id", "invoice_date", "total"])

    # 2. Run the function
    rows = build_vendor_monthly_spend(spark, invoices).collect()
    change = {(r["vendor_id"], r["month"].month): r["change"] for r in rows}

    # 3. Check the answers
    assert change[("V001", 2)] == 50
    assert change[("V002", 3)] is None 
