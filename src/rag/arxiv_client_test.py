import arxiv
import json
import os
import hashlib

client = arxiv.Client()
DOSSIER_CACHE = "data/cache_search"
os.makedirs(DOSSIER_CACHE, exist_ok=True)


def rechercher_arxiv(requete, max_results=5):
    # Nom du fichier de cache (hash = nom toujours valide sous Windows)
    nom = hashlib.md5(f"{requete}|{max_results}".encode()).hexdigest() + ".json"
    chemin = os.path.join(DOSSIER_CACHE, nom)

    # Si le cache existe, on le relit et on s'arrête
    if os.path.exists(chemin):
        with open(chemin, encoding="utf-8") as f:
            return json.load(f)

    # Sinon on interroge arXiv
    recherche = arxiv.Search(query=requete, max_results=max_results)
    articles = []
    for r in client.results(recherche):
        articles.append({
            "arxiv_id": r.get_short_id(),
            "titre": r.title,
            "annee": r.published.year,
            "auteurs": [a.name for a in r.authors],
            "resume": r.summary,
            "pdf_url": r.pdf_url,
        })

    # On sauvegarde pour la prochaine fois
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(articles, f, ensure_ascii=False, indent=2)

    return articles

# une question : le cache nous permet de : si je cherche une requete que jai deja chercher
# ce n'est pas neccessaire de la rechercher une autre fois mais on va returner le resultat
# qui est dans le cache lors de la premiere recherche si ca ? sioui est ce que vous pensez 
# que c'est frequent qu'on aura des recherches similaires dans notre finale utilisation  ?

# Situation	                          Le cache aide ?
# Utilisateur final :  une recherche	  Peu
# Moi               : en développant	  Beaucoup