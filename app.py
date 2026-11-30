import glob
import json
import os
import time

import streamlit as st

from src.agent.agent import lancer_agent
from src.agent.revue_filtree import construire_revue

DOSSIER = "data/historique"
os.makedirs(DOSSIER, exist_ok=True)
MAX_RECHERCHES = 2   # par session (visiteur)


def sauver(question, langue, revue):
    nom = time.strftime("%Y%m%d_%H%M%S") + ".json"
    with open(os.path.join(DOSSIER, nom), "w", encoding="utf-8") as f:
        json.dump({
            "date": time.strftime("%d/%m/%Y %H:%M"),
            "question": question,
            "langue": langue,
            "revue": revue,
        }, f, ensure_ascii=False, indent=2)


def lister():
    items = []
    for chemin in sorted(glob.glob(DOSSIER + "/*.json"), reverse=True):
        with open(chemin, encoding="utf-8") as f:
            items.append((chemin, json.load(f)))
    return items


st.set_page_config(page_title="Veille arXiv", layout="wide")
st.title("Agent de veille scientifique (arXiv)")
st.info("Revues générées automatiquement : elles peuvent contenir des erreurs. Vérifiez les sources.")

# ---- Barre latérale : historique ----
st.sidebar.header("Historique")
historique = lister()
if not historique:
    st.sidebar.caption("Aucune recherche pour l'instant.")
for chemin, item in historique:
    etiquette = f"{item['date']} - {item['question'][:35]}"
    if st.sidebar.button(etiquette, key=chemin):
        st.session_state["revue"] = item["revue"]

# ---- Formulaire ----
question = st.text_input(
    "Question de recherche",
    "What federated learning methods handle non-IID data?",
)
langue = st.radio("Langue de la revue", ["Français", "English"], horizontal=True)

if "nb_recherches" not in st.session_state:
    st.session_state["nb_recherches"] = 0
reste = MAX_RECHERCHES - st.session_state["nb_recherches"]
st.caption(f"Recherches restantes pour cette session : {max(reste, 0)}")

if st.button("Lancer", type="primary", disabled=reste <= 0):
    st.session_state["nb_recherches"] += 1
    with st.spinner("L'agent travaille (3 à 5 minutes la première fois)..."):
        etat = lancer_agent(question, langue)
        revue, _ = construire_revue(etat, langue)
    sauver(question, langue, revue)
    st.session_state["revue"] = revue
    st.rerun()

# ---- Affichage ----
if "revue" in st.session_state:
    st.markdown(st.session_state["revue"])