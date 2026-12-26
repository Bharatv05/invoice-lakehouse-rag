from src.search import search
from src.vector_store import build_index, load_model

if __name__ == "__main__":
    model = load_model()
    collection = build_index("data/contracts", "data/chroma", model)
    print("Stored:", collection.count())

    for hit in search(collection, model, "What is the penalty for paying late?", vendor_id="V001"):
        print(hit["score"], hit["id"])