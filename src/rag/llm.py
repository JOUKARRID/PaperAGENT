import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # lit le fichier .env

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)


def appeler_llm(prompt):
    reponse = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL"),
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )
    return reponse.choices[0].message.content