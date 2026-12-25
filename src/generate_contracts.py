import os
import random
import sys

import pandas as pd

TEMPLATE = """# Supplier Contract: {vendor_name} ({vendor_id})

## Payment Terms
Invoices from {vendor_name} must be paid within {payment_days} days of the invoice date.

## Late Payment
If payment is late, a penalty of {late_fee}% per month applies to the unpaid amount.

## Delivery
{vendor_name} will deliver goods within {delivery_days} days of receiving a purchase order.

## Warranty
Goods are covered by a warranty of {warranty_months} months from the delivery date.

## Termination
Either party may end this contract by giving {notice_days} days of written notice.
"""


def make_terms(rng):
    return {
        "payment_days": rng.choice([15, 30, 45, 60]),
        "late_fee": rng.choice([1.0, 1.5, 2.0, 2.5]),
        "delivery_days": rng.choice([5, 7, 10, 14]),
        "warranty_months": rng.choice([6, 12, 18, 24]),
        "notice_days": rng.choice([30, 60, 90]),
    }


def generate_contracts(raw_dir, contracts_dir):
    """Write one contract per vendor, plus terms.csv with the correct answers."""
    rng = random.Random(7)
    os.makedirs(contracts_dir, exist_ok=True)

    answers = []
    for vendor in pd.read_csv(f"{raw_dir}/vendors.csv").to_dict("records"):
        terms = {**vendor, **make_terms(rng)}
        with open(f"{contracts_dir}/{vendor['vendor_id']}.md", "w", encoding="utf-8") as f:
            f.write(TEMPLATE.format(**terms))
        answers.append(terms)

    pd.DataFrame(answers).to_csv(f"{contracts_dir}/terms.csv", index=False)
    print(f"Wrote {len(answers)} contracts to {contracts_dir}")


if __name__ == "__main__":
    raw = sys.argv[1] if len(sys.argv) > 1 else "data/raw"
    contracts = sys.argv[2] if len(sys.argv) > 2 else "data/contracts"
    generate_contracts(raw, contracts)
