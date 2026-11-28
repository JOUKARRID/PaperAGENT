import json
import re

from src.rag.llm import appeler_llm

VERDICTS = {"soutenue", "partielle", "non_soutenue"}


def decouper_phrases(texte):
    """Une unité = une ligne (ou puce) qui contient une citation [n]."""
    lignes = re.split(r"\n+|(?<=\])\s+(?=[A-ZÀ-Ý])", texte)
    return [l.strip(" -•;") for l in lignes if re.search(r"\[\d+\]", l)]


def juger(phrase, passage):
    prompt = f"""Tu es un vérificateur strict.

PHRASE : {phrase}

PASSAGE : {passage}

Le passage soutient-il la phrase ?
- "soutenue" : le passage dit clairement ce que dit la phrase
- "partielle" : le passage dit seulement une partie, ou le mentionne sans l'expliquer
- "non_soutenue" : le passage ne dit pas cela

Règle : 
si le passage MENTIONNE seulement le nom d'une méthode sans dire ce qu'elle fait,
ou si la phrase affirme plus que le passage, réponds "partielle".
N'utilise "soutenue" que si le passage dit explicitement la même chose.

Réponds UNIQUEMENT avec du JSON : {{"verdict": "soutenue"}}"""

    reponse = appeler_llm(prompt)
    m = re.search(r"\{.*?\}", reponse, re.DOTALL)
    if not m:
        return "non_soutenue"
    try:
        verdict = json.loads(m.group(0)).get("verdict", "")
    except json.JSONDecodeError:
        return "non_soutenue"
    # Contrôle en code : verdict invalide = non soutenue
    return verdict if verdict in VERDICTS else "non_soutenue"


def verifier_note(note):
    """Renvoie une liste de {phrase, citations, verdict}."""
    resultats = []
    passages = note["passages"]
    for phrase in decouper_phrases(note["reponse"]):
        nums = [int(n) for n in re.findall(r"\[(\d+)\]", phrase)]
        valides = [n for n in nums if 1 <= n <= len(passages)]
        if not valides:
            verdict = "non_soutenue"   # citation inventée
        else:
            # soutenue si AU MOINS un passage cité la soutient
            ordre = {"soutenue": 2, "partielle": 1, "non_soutenue": 0}
            verdicts = [juger(phrase, passages[n - 1]) for n in valides]
            verdict = max(verdicts, key=lambda v: ordre[v])
        resultats.append({"phrase": phrase, "citations": nums, "verdict": verdict})
    return resultats


if __name__ == "__main__":
    from src.agent.state import charger

    etat = charger("What federated learning methods handle non-IID data?")
    total = {"soutenue": 0, "partielle": 0, "non_soutenue": 0}
    for sq, note in etat["notes"].items():
        print("\n###", sq[:70])
        for r in verifier_note(note):
            total[r["verdict"]] += 1
            print(f"[{r['verdict']:12s}] {r['phrase'][:110]}")
    print("\nTOTAL :", total)