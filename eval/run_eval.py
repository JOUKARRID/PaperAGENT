import json
import sys
sys.path.insert(0, "src")

from src.rag.index import chercher
from src.rag.hybrid import chercher_hybride, chercher_dense, chercher_bm25

with open("eval/questions.json", encoding="utf-8") as f:
    questions = [q for q in json.load(f) if q["source"]]  # sans les pièges

K = 5


def article_de(id_chunk):
    return id_chunk.split("_")[0]


def evaluer(nom, fonction_ids):
    par_type = {}  # type -> [trouvés, mrr, total]
    for q in questions:
        ids = fonction_ids(q["question"])[:K]
        articles = [article_de(i) for i in ids]
        rangs = [articles.index(s) + 1 for s in q["source"] if s in articles]
        stats = par_type.setdefault(q["type"], [0, 0.0, 0])
        stats[2] += 1
        if rangs:                      # au moins une bonne source trouvée
            stats[0] += 1
            stats[1] += 1 / min(rangs)

    total = sum(s[2] for s in par_type.values())
    trouves = sum(s[0] for s in par_type.values())
    mrr = sum(s[1] for s in par_type.values())
    print(f"{nom:8s} GLOBAL  Recall@{K}={trouves/total:.2f}  MRR={mrr/total:.2f}")
    for t, (tr, m, n) in par_type.items():
        print(f"           {t:12s} Recall@{K}={tr/n:.2f}  MRR={m/n:.2f}  (n={n})")


evaluer("DENSE", lambda q: chercher_dense(q, K))
evaluer("BM25", lambda q: chercher_bm25(q, K))
evaluer("HYBRIDE", lambda q: chercher_hybride(q, K)["ids"][0])






print("\nÉCHECS DU DENSE :")
for q in questions:
    articles = [article_de(i) for i in chercher_dense(q["question"], K)[:K]]
    if not any(s in articles for s in q["source"]):
        print("-", q["question"], "| attendu :", q["source"], "| obtenu :", sorted(set(articles)))