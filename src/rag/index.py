import chromadb
from sentence_transformers import SentenceTransformer

modele = SentenceTransformer("all-MiniLM-L6-v2")

db = chromadb.PersistentClient(path="data/chroma")
collection = db.get_or_create_collection(
    "articles_full", metadata={"hnsw:space": "cosine"}
)


def chercher(question, k=3):
    """Recherche dense simple. Gère l'index vide."""
    if collection.count() == 0:
        return {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}
    v = modele.encode([question]).tolist()
    return collection.query(
        query_embeddings=v, n_results=min(k, collection.count())
    )


if __name__ == "__main__":
    print("Chunks dans la base :", collection.count())
    res = chercher("How does FedProx handle non-IID data?", 3)
    for i in range(len(res["ids"][0])):
        distance = res["distances"][0][i]
        meta = res["metadatas"][0][i]
        print(round(1 - distance, 3), meta["arxiv_id"], meta["titre"])