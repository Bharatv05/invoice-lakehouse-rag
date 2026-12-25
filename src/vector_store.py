import chromadb
from sentence_transformers import SentenceTransformer

from src.chunking import chunk_all

MODEL_NAME = "BAAI/bge-small-en-v1.5"
COLLECTION = "contracts"


def load_model():
    return SentenceTransformer(MODEL_NAME)


def get_collection(db_dir):
    client = chromadb.PersistentClient(path=db_dir)
    return client.get_or_create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})


def build_index(contracts_dir, db_dir, model):
    """Embed every contract chunk and store it in ChromaDB."""
    chunks = chunk_all(contracts_dir)
    texts = [c["text"] for c in chunks]

    collection = get_collection(db_dir)
    collection.upsert(
        ids=[c["id"] for c in chunks],
        documents=texts,
        embeddings=model.encode(texts).tolist(),
        metadatas=[{"vendor_id": c["vendor_id"], "section": c["section"]} for c in chunks],
    )
    return collection
