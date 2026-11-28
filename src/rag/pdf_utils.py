import os
import requests
import pymupdf

DOSSIER_PDF = "data/pdfs"
os.makedirs(DOSSIER_PDF, exist_ok=True)


def telecharger_pdf(arxiv_id):
    """Télécharge le PDF d'un article (une seule fois). Renvoie le chemin."""
    chemin = os.path.join(DOSSIER_PDF, arxiv_id + ".pdf")

    # Cache : si le fichier existe déjà, on ne retélécharge pas
    if os.path.exists(chemin):
        return chemin

    url = f"https://arxiv.org/pdf/{arxiv_id}"
    reponse = requests.get(
        url,
        headers={"User-Agent": "PaperAGENT-student-project"},
        timeout=60,
    )
    reponse.raise_for_status()  # lève une erreur si 403, 404, 429...

    with open(chemin, "wb") as f:
        f.write(reponse.content)
    return chemin


def extraire_pages(chemin_pdf):
    """Renvoie une liste de (numero_de_page, texte)."""
    doc = pymupdf.open(chemin_pdf)
    return [(i + 1, page.get_text()) for i, page in enumerate(doc)]


if __name__ == "__main__":
    chemin = telecharger_pdf("1602.05629v4")  # FedAvg
    pages = extraire_pages(chemin)

    print("PDF :", chemin)
    print("Taille :", os.path.getsize(chemin) // 1024, "Ko")
    print("Nombre de pages :", len(pages))
    print("Caractères page 1 :", len(pages[0][1]))
    print()
    print("--- Début de la page 1 ---")
    print(pages[0][1][:600])