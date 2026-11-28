import re
from src.rag.hybrid import chercher_hybride
from src.rag.index import chercher
from src.rag.llm import appeler_llm


def repondre(question, k=5, utiliser_hybride=True, langue="English"):
    # 1. Récupérer les passages (toujours en anglais : les articles le sont)
    if utiliser_hybride:
        res = chercher_hybride(question, k)
    else:
        res = chercher(question, k)
    textes = res["documents"][0]
    metas = res["metadatas"][0]

    # 2. Les numéroter dans le prompt
    passages = ""
    for i, texte in enumerate(textes, start=1):
        passages += f"[{i}] {texte}\n\n"

    prompt = f"""Tu es un assistant de veille scientifique.
Réponds à la question UNIQUEMENT à partir des passages ci-dessous.
Rédige la réponse en {langue}. Si {langue} est le français, écris "apprentissage fédéré" (jamais "fédéré learning").
Cite chaque affirmation avec le numéro du passage, par exemple [1] ou [2].
Termine chaque phrase par sa citation.
Utilise exactement le format [1], avec des crochets droits.
Si les passages ne contiennent pas la réponse, écris exactement, dans tous les cas
(même si tu réponds en anglais) : "Information non trouvée dans les sources."
Ne cite jamais un numéro qui n'est pas dans la liste.

PASSAGES :
{passages}
QUESTION : {question}

RÉPONSE :"""

    # 3. Appeler le LLM
    reponse = appeler_llm(prompt)

    # 3 bis. Normaliser le format des citations (en code)
    reponse = reponse.replace("【", "[").replace("】", "]")

    # 4. Vérifier en code que les numéros cités existent
    numeros = set(int(n) for n in re.findall(r"\[(\d+)\]", reponse))
    invalides = [n for n in numeros if n < 1 or n > len(textes)]

    return reponse, metas, invalides, textes


def afficher(question, langue="English"):
    reponse, metas, invalides, _ = repondre(question, langue=langue)

    print("=" * 60)
    print("QUESTION :", question)
    print()
    print(reponse)

    if "Information non trouvée" in reponse:
        return

    citees = sorted(set(int(n) for n in re.findall(r"\[(\d+)\]", reponse)))
    print()
    print("SOURCES :")
    for i in citees:
        if 1 <= i <= len(metas):
            m = metas[i - 1]
            page = m.get("page", "abstract")
            print(f"[{i}] arXiv:{m['arxiv_id']} (p. {page}) - {m['titre']} ({m['annee']})")

    if invalides:
        print("\nATTENTION, citations inventées :", invalides)


if __name__ == "__main__":
    for q in [
        "What is the FedAvg algorithm, step by step?",
        "What term does FedProx add to the local objective?",
        "What is the capital of France?",
    ]:
        afficher(q, "Français")