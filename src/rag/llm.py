import os
import re
import time

from dotenv import load_dotenv
from openai import OpenAI, RateLimitError

load_dotenv()

MAX_ESSAIS = 6

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
    max_retries=0,
)


def _attente(erreur):
    """Lit 'try again in 9.38s' dans le message, sinon 10 s."""
    m = re.search(r"try again in ([\d.]+)s", str(erreur))
    return float(m.group(1)) + 1 if m else 10


def appeler_llm(prompt):
    for essai in range(1, MAX_ESSAIS + 1):
        try:
            reponse = client.chat.completions.create(
                model=os.getenv("GROQ_MODEL"),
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