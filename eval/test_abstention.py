import json
from src.rag.rag import repondre

with open("eval/questions.json", encoding="utf-8") as f:
    pieges = [q for q in json.load(f) if q["type"] == "piege"]

refus = 0
for q in pieges:
    reponse, _, _, _ = repondre(q["question"])
    ok = "Information non trouvée" in reponse
    refus += ok
    print("OK " if ok else "RATE", q["question"])

print(f"\nAbstention : {refus}/{len(pieges)}")