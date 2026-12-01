import arxiv
import json
import os
import hashlib

client = arxiv.Client(page_size=10, delay_seconds=5, num_retries=2)
DOSSIER_CACHE = "data/cache_search"
os.makedirs(DOSSIER_CACHE, exist_ok=True)


def rechercher_arxiv(requete, max_results=5):
    nom = hashlib.md5(f"{requete}|{max_results}".encode()).hexdigest() + ".json"
    chemin = os.path.join(DOSSIER_CACHE, nom)

    if os.path.exists(chemin):
        with open(chemin, encoding="utf-8") as f:
            return json.load(f)

    recherche = arxiv.Search(query=requete, max_results=max_results)
    articles = []
    try:
        for r in client.results(recherche):
            articles.append({
                "arxiv_id": r.get_short_id(),
                "titre": r.title,
                "annee": r.published.year,
                "auteurs": [a.name for a in r.authors],
                "resume": r.summary,
                "pdf_url": r.pdf_url,
            })
    except arxiv.HTTPError as e:
        print("arXiv indisponible :", e)
        return articles  # pas de cache écrit : on pourra réessayer plus tard

    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(articles, f, ensure_ascii=False, indent=2)
    return articles