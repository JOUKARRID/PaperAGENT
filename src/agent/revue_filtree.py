import re

from src.agent.state import charger
from src.agent.verify import verifier_note

TEXTES = {
    "Français": {
        "titre": "Mini-revue",
        "partiel": " ⚠",
        "legende": "⚠ = la source soutient seulement une partie de la phrase.",
        "bilan": "✅ {t} affirmations contrôlées automatiquement : {s} confirmées par la source, {p} partiellement (⚠).",
        "retirees": " {n} affirmation(s) non confirmée(s) ont été retirées.",
        "vides": " {v} aspect(s) du sujet non trouvé(s) dans les articles.",
    },
    "English": {
        "titre": "Mini-review",
        "partiel": " ⚠",
        "legende": "⚠ = the source supports only part of the sentence.",
        "bilan": "✅ {t} statements checked automatically: {s} confirmed by the source, {p} partially (⚠).",
        "retirees": " {n} unconfirmed statement(s) were removed.",
        "vides": " {v} aspect(s) of the topic not found in the articles.",
    },
}


def citations_en_id(phrase, metas):
    """Remplace [n] par [arXiv:ID, p.X] et supprime les doublons exacts."""
    vues = set()

    def remplacer(m):
        n = int(m.group(1))
        if not (1 <= n <= len(metas)):
            return "[CITATION INVALIDE]"
        cite = f"[arXiv:{metas[n-1]['arxiv_id']}, p.{metas[n-1]['page']}]"
        if cite in vues:
            return ""
        vues.add(cite)
        return cite

    return re.sub(r"\[(\d+)\]", remplacer, phrase).strip()


def construire_revue(etat, langue="English"):
    t = TEXTES[langue]
    titres = etat.get("titres", {})
    texte = f"# {t['titre']} : {etat['question']}\n\n"
    stats = {"soutenue": 0, "partielle": 0, "non_soutenue": 0}
    vides = 0

    for sq, note in etat["notes"].items():
        section = ""
        gardees = 0
        for r in verifier_note(note):
            stats[r["verdict"]] += 1
            if r["verdict"] == "non_soutenue":
                continue
            phrase = citations_en_id(r["phrase"], note["metas"])
            if r["verdict"] == "partielle":
                phrase += t["partiel"]
            section += f"- {phrase}\n"
            gardees += 1

        if gardees == 0:
            vides += 1   # section sans source : retirée, mais signalée en bas
            continue
        texte += f"## {titres.get(sq, sq)}\n\n{section}\n"

    total = sum(stats.values())
    texte += "---\n"
    ligne = t["bilan"].format(t=total, s=stats["soutenue"], p=stats["partielle"])
    if stats["non_soutenue"]:
        ligne += t["retirees"].format(n=stats["non_soutenue"])
    if vides:
        ligne += t["vides"].format(v=vides)
    texte += ligne + "\n\n"
    if stats["partielle"]:
        texte += f"*{t['legende']}*\n"
    return texte, stats


if __name__ == "__main__":
    etat = charger("What federated learning methods handle non-IID data?")
    revue, _ = construire_revue(etat, etat.get("langue", "English"))
    print(revue)