from src.silver import BUSINESS_COLS, clean_invoices, label_invoices


def test_bad_date_is_rejected(spark):
    df = spark.createDataFrame(
        [("T1", "V001", "not-a-date", "100.00", "18.00", "118.00")],
        BUSINESS_COLS,
    )
    row = label_invoices(clean_invoices(df)).first()
    assert row["reject_reason"] == "bad_invoice_date"


def test_slash_date_is_accepted(spark):
    df = spark.createDataFrame(
        [("T2", "V002", "25/04/2026", "100.00", "18.00", "118.00")],
        BUSINESS_COLS,
    )
    row = label_invoices(clean_invoices(df)).first()
    assert row["reject_reason"] == ""
