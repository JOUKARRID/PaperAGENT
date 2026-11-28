import re
import chromadb
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

modele = SentenceTransformer("all-MiniLM-L6-v2")
db = chromadb.PersistentClient(path="data/chroma")
collection = db.get_or_create_collection(
    "articles_full", metadata={"hnsw:space": "cosine"}
)

# 1. Charger tous les chunks depuis Chroma (une seule fois)
donnees = collection.get(include=["documents", "metadatas"])
IDS = donnees["ids"]
TEXTES = donnees["documents"]
METAS = donnees["metadatas"]


def tokeniser(texte):
    return re.findall(r"\w+", texte.lower())


# 2. Index BM25 (None si l'index est vide)
bm25 = BM25Okapi([tokeniser(t) for t in TEXTES]) if TEXTES else None


def chercher_dense(question, n=20):
    if collection.count() == 0:
        return []
    v = modele.encode([question]).tolist()
    res = collection.query(query_embeddings=v, n_results=min(n, collection.count()))
    return res["ids"][0]


def chercher_bm25(question, n=20):
    if bm25 is None:
        return []
    scores = bm25.get_scores(tokeniser(question))
    classement = sorted(range(len(IDS)), key=lambda i: scores[i], reverse=True)
    return [IDS[i] for i in classement[:n]]


def fusion_rrf(listes, k=60):
    scores = {}
    for liste in listes:
        for rang, id_chunk in enumerate(liste, start=1):
            scores[id_chunk] = scores.get(id_chunk, 0) + 1 / (k + rang)
    return sorted(scores, key=scores.get, reverse=True)


def chercher_hybride(question, k=5):
    """Même format de sortie que chercher() de index.py."""
    ids_fusion = fusion_rrf([chercher_dense(question), chercher_bm25(question)])[:k]
    position = {id_: i for i, id_ in enumerate(IDS)}
    return {
        "ids": [ids_fusion],
        "documents": [[TEXTES[position[i]] for i in ids_fusion]],
        "metadatas": [[METAS[position[i]] for i in ids_fusion]],
    }


def ajouter_article(article):
    """Indexe un nouvel article (abstract + texte complet) dans Chroma et BM25."""
    global IDS, TEXTES, METAS, bm25
    from src.rag.chunking_pdf import chunks_article

    if any(i.startswith(article["arxiv_id"] + "_") for i in IDS):
        return 0  # déjà indexé

    nouveaux = [{
        "id": article["arxiv_id"] + "_abs",
        "texte": article["titre"] + ". " + article["resume"].replace("\n", " "),
        "meta": {"arxiv_id": article["arxiv_id"], "titre": article["titre"],
                 "annee": article["annee"], "section": "abstract"},
    }]
    try:
        nouveaux += chunks_article(article)
    except Exception as e:
        print("PDF ignoré :", article["arxiv_id"], e)

    textes = [c["texte"] for c in nouveaux]
    collection.upsert(
        ids=[c["id"] for c in nouveaux],
        embeddings=modele.encode(textes).tolist(),
        documents=textes,
        metadatas=[c["meta"] for c in nouveaux],
    )
    IDS += [c["id"] for c in nouveaux]
    TEXTES += textes
    METAS += [c["meta"] for c in nouveaux]
    bm25 = BM25Okapi([tokeniser(t) for t in TEXTES])
    return len(nouveaux)


if __name__ == "__main__":
    print("Chunks dans l'index :", len(IDS))
    q = "What term does FedProx add to the local objective?"
    for nom, ids in [("DENSE", chercher_dense(q, 5)), ("BM25", chercher_bm25(q, 5))]:
        print(nom, ids)
    print("HYBRIDE", chercher_hybride(q, 5)["ids"][0])