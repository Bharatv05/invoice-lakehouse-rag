import re


def find_vendor(question):
    """Return the vendor ID in the question, or None if there isn't exactly one."""
    ids = set(re.findall(r"\bV\d{3}\b", question.upper()))
    return ids.pop() if len(ids) == 1 else None


def search(collection, model, question, k=3, vendor_id=None):
    """Return the k chunks closest in meaning to the question."""
    result = collection.query(
        query_embeddings=[model.encode(question).tolist()],
        n_results=k,
        where={"vendor_id": vendor_id} if vendor_id else None,
    )
    return [
        {"id": i, "text": text, "score": round(1 - distance, 3)}
        for i, text, distance in zip(
            result["ids"][0], result["documents"][0], result["distances"][0]
        )
    ]
