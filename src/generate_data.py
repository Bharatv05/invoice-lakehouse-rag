import os
import random
import sys
from datetime import date, timedelta

import pandas as pd
from faker import Faker

fake = Faker("en_IN")


def make_vendors(n):
    return [{"vendor_id": f"V{i:03d}", "vendor_name": fake.company()} for i in range(1, n + 1)]


def make_invoice(number, vendors):
    vendor = random.choice(vendors)
    invoice_date = date(2026, 1, 1) + timedelta(days=random.randint(0, 330))
    amount = round(random.uniform(1000, 100000), 2)
    tax = round(amount * 0.18, 2)
    return {
        "invoice_id": f"INV{number:05d}",
        "vendor_id": vendor["vendor_id"],
        "invoice_date": invoice_date.isoformat(),
        "amount": amount,
        "tax": tax,
        "total": round(amount + tax, 2),
    }


def add_missing_vendors(df, n):
    df = df.copy()
    rows = df.sample(n, random_state=1).index
    df.loc[rows, "vendor_id"] = None
    return df


def add_wrong_totals(df, n):
    df = df.copy()
    rows = df.sample(n, random_state=42).index
    df.loc[rows, "total"] = df.loc[rows, "total"] + 500
    return df


def add_bad_dates(df, n):
    df = df.copy()
    rows = df.sample(n, random_state=23).index
    df.loc[rows, "invoice_date"] = pd.to_datetime(df.loc[rows, "invoice_date"]).dt.strftime("%d/%m/%Y")
    return df


def add_duplicates(df, n):
    return pd.concat([df, df.sample(n, random_state=13)], ignore_index=True)


def generate(raw_dir):
    """Write vendors.csv and a deliberately messy invoices.csv."""
    Faker.seed(42)
    random.seed(42)
    os.makedirs(raw_dir, exist_ok=True)

    vendors = make_vendors(20)
    df = pd.DataFrame([make_invoice(i, vendors) for i in range(1, 1001)])
    df = add_missing_vendors(df, 30)
    df = add_wrong_totals(df, 20)
    df = add_bad_dates(df, 40)
    df = add_duplicates(df, 50)

    df.to_csv(f"{raw_dir}/invoices.csv", index=False)
    pd.DataFrame(vendors).to_csv(f"{raw_dir}/vendors.csv", index=False)
    print(f"Wrote {len(df)} invoices and {len(vendors)} vendors to {raw_dir}")


if __name__ == "__main__":
    generate(sys.argv[1] if len(sys.argv) > 1 else "data/raw")
