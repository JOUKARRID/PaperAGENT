import re

from src.rag.llm import appeler_llm


def citations_en_id(note):
    """Remplace [n] par [arXiv:ID, p.X] en code, grâce aux métadonnées."""
    metas = note["metas"]

    def remplacer(m):
        n = int(m.group(1))
        if 1 <= n <= len(metas):
            src = metas[n - 1]
            return f"[arXiv:{src['arxiv_id']}, p.{src['page']}]"
        return "[CITATION INVALIDE]"

    return re.sub(r"\[(\d+)\]", remplacer, note["reponse"])


def rediger_revue(etat):
    blocs = ""
    for sq, note in etat["notes"].items():
        blocs += f"### {sq}\n{citations_en_id(note)}\n\n"

    prompt = f"""Tu rédiges une mini-revue de littérature en français.

Question de recherche : {etat['question']}

Notes (une par sous-question). Les références [arXiv:..., p.X] sont définitives.

{blocs}
Consignes :
- Courte introduction, une section par sous-question, conclusion de 2 phrases.
- Utilise UNIQUEMENT les informations des notes, sans rien ajouter.
- Recopie les références [arXiv:..., p.X] exactement, sans les modifier.
- Si une note dit « Information non trouvée », écris-le pour cette section.
- Écris toujours "apprentissage fédéré" en français, jamais "fédéré learning" et toutes autres formulations qui provoque des mélanges comme ça.
"""
    return appeler_llm(prompt)


if __name__ == "__main__":
    from src.agent.state import charger
    etat = charger("What federated learning methods handle non-IID data?")
    print(rediger_revue(etat))