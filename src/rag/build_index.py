import chromadb
from sentence_transformers import SentenceTransformer

from src.rag.corpus import corpus
from src.rag.chunks import chunks as chunks_abstracts
from src.rag.chunking_pdf import chunks_article

modele = SentenceTransformer("all-MiniLM-L6-v2")
db = chromadb.PersistentClient(path="data/chroma")
collection = db.get_or_create_collection(
    "articles_full", metadata={"hnsw:space": "cosine"}
)

# 1. Tous les chunks : abstracts + texte complet des PDF
tous = list(chunks_abstracts)
for id_article, article in corpus.items():
    try:
        tous += chunks_article(article)
        print("OK  ", id_article)
    except Exception as e:
        print("ECHEC", id_article, e)  # on continue avec les autres

# 2. Indexer
textes = [c["texte"] for c in tous]
vecteurs = modele.encode(textes, show_progress_bar=True).tolist()
collection.upsert(
    ids=[c["id"] for c in tous],
    embeddings=vecteurs,
    documents=textes,
    metadatas=[c["meta"] for c in tous],
)
print("Chunks dans la base :", collection.count())