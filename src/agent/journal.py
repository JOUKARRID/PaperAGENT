import json
import os
import time

CHEMIN_JOURNAL = "data/journal.jsonl"


def journaliser(outil, entree, sortie, duree):
    os.makedirs("data", exist_ok=True)
    ligne = {
        "heure": time.strftime("%H:%M:%S"),
        "outil": outil,
        "entree": str(entree)[:200],
        "sortie": str(sortie)[:200],
        "duree_s": round(duree, 2),
    }
    with open(CHEMIN_JOURNAL, "a", encoding="utf-8") as f:
        f.write(json.dumps(ligne, ensure_ascii=False) + "\n")


def mesurer(outil, fonction, *args, **kwargs):
    """Appelle fonction(*args), note le temps et journalise."""
    debut = time.time()
    resultat = fonction(*args, **kwargs)
    journaliser(outil, args, resultat, time.time() - debut)
    return resultat