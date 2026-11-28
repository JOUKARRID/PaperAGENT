import json
import re

from src.rag.llm import appeler_llm


def traduire_titres(sous_questions, langue):
    """Renvoie {sous_question_anglaise: titre_affiché}."""
    identite = {sq: sq for sq in sous_questions}
    if langue != "Français":
        return identite

    prompt = f"""Traduis en français chacune de ces questions, dans le même ordre.
Écris "apprentissage fédéré" pour "federated learning".
Réponds UNIQUEMENT avec une liste JSON de chaînes, sans texte autour.

{json.dumps(sous_questions, ensure_ascii=False)}"""

    reponse = appeler_llm(prompt)
    m = re.search(r"\[.*\]", reponse, re.DOTALL)
    if not m:
        return identite
    try:
        liste = json.loads(m.group(0))
    except json.JSONDecodeError:
        return identite

    # Contrôle en code : même nombre d'éléments, tous des chaînes
    if len(liste) != len(sous_questions) or not all(isinstance(t, str) for t in liste):
        return identite
    return dict(zip(sous_questions, liste))