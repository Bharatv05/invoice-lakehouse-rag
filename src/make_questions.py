import os
import random

import pandas as pd

# section id: (column in terms.csv, four ways to ask)
TOPICS = {
    "payment-terms": ("payment_days", [
        "How many days do we have to pay {v}?",
        "What are the payment terms for {v}?",
        "When is an invoice from {v} due?",
        "How long can we wait before paying {v}?",
    ]),
    "late-payment": ("late_fee", [
        "What is the late payment penalty for {v}?",
        "What happens if we pay {v} late?",
        "How much extra does {v} charge on overdue invoices?",
        "What monthly fee applies if we miss {v}'s due date?",
    ]),
    "delivery": ("delivery_days", [
        "How fast does {v} deliver?",
        "What is the delivery time for {v}?",
        "How soon will goods arrive from {v}?",
        "How many days after a purchase order does {v} ship goods?",
    ]),
    "warranty": ("warranty_months", [
        "How long is the warranty from {v}?",
        "How many months are goods from {v} covered?",
        "If a product from {v} breaks, how long are we protected?",
        "What guarantee period does {v} offer?",
    ]),
    "termination": ("notice_days", [
        "How do we end the contract with {v}?",
        "What notice period does {v} need?",
        "How many days of notice to cancel with {v}?",
        "How early must we tell {v} that we are leaving?",
    ]),
}

NOT_IN_CONTRACT = [
    "How much did we spend with {v}?",
    "Who is the CEO of {v}?",
    "What discount does {v} give on large orders?",
    "What is the phone number of {v}?",
    "Which city is {v} based in?",
]

NO_VENDOR = [
    "What is the late payment penalty?",
    "How long is the warranty?",
    "When do we have to pay?",
    "How fast is delivery?",
    "How do we end the contract?",
]


def make_questions(terms):
    """40 answerable, 5 not in the contract and 5 with no vendor."""
    rng = random.Random(11)
    rows = []
    for section, (column, phrasings) in TOPICS.items():
        for i, vendor in enumerate(rng.sample(terms, 8)):
            v = vendor["vendor_id"]
            rows.append({
                "question": phrasings[i % 4].format(v=v),
                "kind": "answerable",
                "expected": vendor[column],
                "source": f"{v}-{section}",
            })
    for text, vendor in zip(NOT_IN_CONTRACT, rng.sample(terms, 5)):
        rows.append({"question": text.format(v=vendor["vendor_id"]), "kind": "not_found"})
    for text in NO_VENDOR:
        rows.append({"question": text, "kind": "no_vendor"})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    terms = pd.read_csv("data/contracts/terms.csv").to_dict("records")
    questions = make_questions(terms)
    os.makedirs("eval", exist_ok=True)
    questions.to_csv("eval/questions.csv", index=False)
    print(questions["kind"].value_counts().to_string())
