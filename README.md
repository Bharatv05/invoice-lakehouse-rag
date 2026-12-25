# Invoice Lakehouse

![tests](https://github.com/Bharatv05/invoice-lakehouse-rag/actions/workflows/tests.yml/badge.svg)

A PySpark and Delta Lake pipeline that turns messy supplier invoices into
trusted spend reports, using a Bronze / Silver / Gold design.

```mermaid
flowchart LR
    A[Raw CSVs] --> B[Bronze<br/>unchanged copy]
    B --> C[Silver<br/>clean and typed]
    B --> D[Rejected<br/>with reasons]
    C --> E[Gold<br/>spend reports]
```

## Results

| Check | Result |
|---|---|
| Raw invoice rows | 1,050 |
| Duplicates removed | 50 |
| Valid invoices | 950 |
| Rejected: missing vendor | 30 |
| Rejected: wrong total | 20 |
| Total spend, equal in Silver and Gold | 55,259,184.66 |

## Run it

Needs Python 3.11 and Java 17.

```bash
pip install -r requirements.txt
python -m src.pipeline
python -m pytest -q
```

## Gold tables

| Table | One row per |
|---|---|
| `vendor_spend` | vendor |
| `monthly_spend` | month |
| `vendor_monthly_spend` | vendor per month |

## Design decisions

- **Bronze keeps every column as text**, so a bad value is never lost.
- **Bad rows are kept with a reason**, not deleted.
- **Dates in other formats are repaired**, because they are still valid.
- **The change is empty when the previous month has no invoices.** It is not treated as zero spend.
- **Rerunning gives the same result**, so a failed run can be repeated safely.

## Limitations

- The data is synthetic, with errors added on purpose.
- Spark runs on one machine, not a cluster.
- Each run is a full reload, not incremental.

## Next

- A question-answering assistant (RAG) over supplier contracts.
