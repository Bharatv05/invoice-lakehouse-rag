import pandas as pd
from sentence_transformers import SentenceTransformer

from src.search import find_vendor, search
from src.vector_store import build_index

MODELS = {
    "MiniLM": "sentence-transformers/all-MiniLM-L6-v2",
    "BGE": "BAAI/bge-small-en-v1.5",
}


def score_search(collection, model, questions, use_filter):
    """Check if the correct section came first, or in the top 3."""
    rows = []
    for q in questions.to_dict("records"):
        vendor_id = find_vendor(q["question"]) if use_filter else None
        ids = [h["id"] for h in search(collection, model, q["question"], k=3, vendor_id=vendor_id)]
        rows.append({
            "question": q["question"],
            "source": q["source"],
            "got": ids[0],
            "top1": ids[0] == q["source"],
            "top3": q["source"] in ids,
        })
    return pd.DataFrame(rows)


def compare(questions, contracts_dir="data/contracts", db_root="/content/eval_db"):
    """Return a summary table and the detailed results for each setup."""
    questions = questions[questions["kind"] == "answerable"]
    summary, details = [], {}
    for name, path in MODELS.items():
        model = SentenceTransformer(path)
        collection = build_index(contracts_dir, f"{db_root}/{name}", model)
        for use_filter in [False, True]:
            result = score_search(collection, model, questions, use_filter)
            details[(name, use_filter)] = result
            summary.append({
                "model": name,
                "vendor filter": use_filter,
                "top 1": f"{result['top1'].sum()}/{len(result)}",
                "top 3": f"{result['top3'].sum()}/{len(result)}",
            })
    return pd.DataFrame(summary), details
