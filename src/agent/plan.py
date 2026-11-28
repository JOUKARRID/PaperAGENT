import json
import re

from src.rag.llm import appeler_llm


def planifier(question):
    prompt = f"""Tu aides à écrire une mini-revue de littérature scientifique.

Grande question : {question}

Donne :
1. "sous_questions" : 3 questions en anglais (définition du problème, méthodes, limites).
2. "requetes" : 4 requêtes pour l'API arXiv, en anglais.
   Format arXiv : all:mot1 AND all:mot2   ou   ti:NomDeMethode
   Exemples : all:federated learning AND all:non-IID   |   ti:FedProx

Réponds UNIQUEMENT avec du JSON, sans texte autour, sous cette forme :
{{"sous_questions": ["...", "..."], "requetes": ["...", "..."]}}"""

    reponse = appeler_llm(prompt)

    # Extraire le JSON même si le LLM ajoute du texte ou des ```
    m = re.search(r"\{.*\}", reponse, re.DOTALL)
    if not m:
        raise ValueError("Pas de JSON dans la réponse : " + reponse[:200])
    plan = json.loads(m.group(0))

    # Validation en code (on ne fait pas confiance au LLM)
    sous_questions = [s for s in plan.get("sous_questions", []) if isinstance(s, str)][:5]
    requetes = [r for r in plan.get("requetes", []) if isinstance(r, str)][:5]
    if not sous_questions or not requetes:
        raise ValueError("Plan incomplet : " + str(plan))

    return sous_questions, requetes

def reformuler(sous_question, requetes_essayees):
    prompt = f"""Cette sous-question d'une revue de littérature est mal couverte :
{sous_question}

Requêtes arXiv DÉJÀ essayées (ne les répète pas) :
{requetes_essayees}

Propose 2 NOUVELLES requêtes arXiv en anglais, avec des termes différents
(synonymes, noms de méthodes précis).
Format : all:mot1 AND all:mot2   ou   ti:NomDeMethode
Réponds UNIQUEMENT avec du JSON : {{"requetes": ["...", "..."]}}"""

    reponse = appeler_llm(prompt)
    m = re.search(r"\{.*\}", reponse, re.DOTALL)
    if not m:
        return []
    try:
        requetes = json.loads(m.group(0)).get("requetes", [])
    except json.JSONDecodeError:
        return []
    return [r for r in requetes if isinstance(r, str) and r not in requetes_essayees][:3]


if __name__ == "__main__":
    sq, rq = planifier("What federated learning methods handle non-IID data?")
    print("SOUS-QUESTIONS :")
    for s in sq:
        print(" -", s)
    print("REQUÊTES :")
    for r in rq:
        print(" -", r)