from sentence_transformers import SentenceTransformer
from src.rag.chunks import chunks

# 1. Charger le modèle (téléchargé automatiquement la 1re fois)
modele = SentenceTransformer("all-MiniLM-L6-v2")

# 2. Transformer tous les textes en vecteurs
textes = [c["texte"] for c in chunks]
vecteurs = modele.encode(textes)

if __name__ == "__main__":
    print("Nombre de vecteurs :", len(vecteurs))
    print("Taille d'un vecteur :", len(vecteurs[0]))
    print("5 premiers nombres :", vecteurs[0][:5])

    # 3. Test : une question, comparée à tous les chunks
    from sentence_transformers import util

    question = "How does FedProx handle non-IID data?"
    v_question = modele.encode(question)
    scores = util.cos_sim(v_question, vecteurs)[0]

    # 4. Afficher les 3 plus proches
    classement = sorted(range(len(chunks)), key=lambda i: float(scores[i]), reverse=True)
    for i in classement[:3]:
        print(round(float(scores[i]), 3), chunks[i]["meta"]["titre"])