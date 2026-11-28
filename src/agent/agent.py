from src.agent.state import charger, sauvegarder, etat_initial
from src.agent.plan import planifier, reformuler
from src.agent.journal import mesurer
from src.agent.traduction import traduire_titres
from src.rag.arxiv_client_test import rechercher_arxiv
from src.rag.hybrid import ajouter_article, chercher_hybride
from src.rag.rag import repondre

MAX_ITERATIONS = 3
SEUIL_ARTICLES = 3


def articles_recuperes(sous_question, k=10):
    res = chercher_hybride(sous_question, k)
    return {m["arxiv_id"] for m in res["metadatas"][0]}


def lancer_agent(question, langue="English"):
    etat = charger(question)

    # Autre langue demandée : on repart de zéro (les notes seraient dans l'ancienne langue)
    if etat.get("langue") != langue:
        etat = etat_initial(question)
        etat["langue"] = langue

    # Recherche déjà terminée pour cette question et cette langue : on la réutilise
    if etat.get("termine"):
        return etat

    # 1. PLANIFIER (une seule fois)
    if not etat["sous_questions"]:
        sous_questions, requetes = mesurer("planifier", planifier, question)
        etat["sous_questions"] = sous_questions
        etat["requetes_a_faire"] = requetes
        sauvegarder(etat)
        print("Plan créé :", len(sous_questions), "sous-questions")

    # 2. BOUCLE
    while etat["iteration"] < MAX_ITERATIONS:
        etat["iteration"] += 1
        print(f"\n--- Itération {etat['iteration']} ---")

        # 2.1 Rechercher
        for requete in etat.get("requetes_a_faire", []):
            if requete in etat["requetes_essayees"]:
                continue
            resultats = mesurer("rechercher_arxiv", rechercher_arxiv, requete, 3)
            for article in resultats:
                etat["articles"][article["arxiv_id"]] = article
            etat["requetes_essayees"].append(requete)
            print("Requête :", requete)
        etat["requetes_a_faire"] = []
        sauvegarder(etat)

        # 2.2 Indexer
        for article in etat["articles"].values():
            n = mesurer("ajouter_article", ajouter_article, article)
            if n:
                print("Indexé :", article["arxiv_id"], f"({n} chunks)")
        sauvegarder(etat)

        # 2.3 Lire + 2.4 Couverture
        faibles = []
        for sq in etat["sous_questions"]:
            reponse, metas, _, textes = mesurer("repondre", repondre, sq, 5, langue=langue)
            sources = articles_recuperes(sq, k=10)
            etat["notes"][sq] = {
                "reponse": reponse,
                "sources": sorted(sources),
                "metas": [
                    {"arxiv_id": m["arxiv_id"], "page": m.get("page", "abstract")}
                    for m in metas
                ],
                "passages": textes,
            }
            print(f"[{len(sources)} articles] {sq[:70]}")
            if len(sources) < SEUIL_ARTICLES:
                faibles.append(sq)
        sauvegarder(etat)

        if not faibles:
            print("Couverture suffisante.")
            break

        print("Sous-questions faibles :", len(faibles))

        if etat["iteration"] < MAX_ITERATIONS:
            for sq in faibles:
                nouvelles = mesurer("reformuler", reformuler, sq, etat["requetes_essayees"])
                etat["requetes_a_faire"] += nouvelles
            sauvegarder(etat)

    # 3. Titres affichés (traduits si la langue est le français)
    etat["titres"] = traduire_titres(etat["sous_questions"], langue)
    etat["termine"] = True
    sauvegarder(etat)
    return etat


if __name__ == "__main__":
    lancer_agent("What federated learning methods handle non-IID data?", "English")