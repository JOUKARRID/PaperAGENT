import json
import os

CHEMIN_ETAT = "data/state.json"


def etat_initial(question):
    return {
        "question": question,
        "sous_questions": [],      # les petites questions
        "requetes_essayees": [],   # les mots-clés déjà envoyés à arXiv
        "articles": {},            # id -> infos de l'article
        "notes": {},               # sous-question -> réponse avec citations
        "iteration": 0,
    }


def sauvegarder(etat):
    os.makedirs("data", exist_ok=True)
    with open(CHEMIN_ETAT, "w", encoding="utf-8") as f:
        json.dump(etat, f, ensure_ascii=False, indent=2)


def charger(question):
    """Reprend l'état sauvegardé s'il existe pour cette question, sinon en crée un."""
    if os.path.exists(CHEMIN_ETAT):
        with open(CHEMIN_ETAT, encoding="utf-8") as f:
            etat = json.load(f)
        if etat["question"] == question:
            return etat
    return etat_initial(question)


if __name__ == "__main__":
    etat = charger("Quelles méthodes d'apprentissage fédéré gèrent le non-IID ?")
    etat["iteration"] += 1
    sauvegarder(etat)
    print("Itération :", etat["iteration"])