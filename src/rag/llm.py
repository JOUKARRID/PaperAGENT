import os
import re
import time

from dotenv import load_dotenv
from openai import OpenAI, RateLimitError

load_dotenv()  # lit .env en local

MAX_ESSAIS = 6


def _lire(nom):
    """Variable d'environnement (local) ou Secrets Streamlit (déploiement)."""
    valeur = os.getenv(nom)
    if valeur:
        return valeur
    try:
        import streamlit as st
        return st.secrets.get(nom)
    except Exception:
        return None


client = OpenAI(
    api_key=_lire("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
    max_retries=0,   # on gère nous-mêmes les nouvelles tentatives
)


def _attente(erreur):
    """Lit 'try again in 9.38s' dans le message, sinon 10 s."""
    m = re.search(r"try again in ([\d.]+)s", str(erreur))
    return float(m.group(1)) + 1 if m else 10


def appeler_llm(prompt):
    for essai in range(1, MAX_ESSAIS + 1):
        try:
            reponse = client.chat.completions.create(
                model=_lire("GROQ_MODEL"),
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
            )
            return reponse.choices[0].message.content
        except RateLimitError as e:
            if essai == MAX_ESSAIS:
                raise
            attente = _attente(e)
            print(f"Limite Groq atteinte, pause de {attente:.0f} s (essai {essai}/{MAX_ESSAIS})")
            time.sleep(attente)