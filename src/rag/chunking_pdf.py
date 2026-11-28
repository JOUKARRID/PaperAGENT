import re
from src.rag.pdf_utils import telecharger_pdf, extraire_pages
from src.rag.corpus import corpus


def nettoyer(texte):
    texte = texte.replace("ﬁ", "fi").replace("ﬂ", "fl")
    texte = re.sub(r"-\n(\w)", r"\1", texte)    # mots coupés : im-\nprove -> improve
    texte = texte.replace("\n", " ")            # retours à la ligne -> espaces
    texte = re.sub(r"\s+", " ", texte)          # espaces multiples -> un seul
    return texte.strip()


def couper_references(pages):
    """Garde les pages jusqu'à la section References (incluse partiellement)."""
    resultat = []
    for num, texte in pages:
        m = re.search(r"\n\s*References\s*\n", texte)
        if m:
            texte = texte[:m.start()]
            if texte.strip():
                resultat.append((num, texte))
            break  # on s'arrête : tout ce qui suit est bibliographie
        resultat.append((num, texte))
    return resultat


def decouper(texte, taille=1500, chevauchement=250):
    morceaux, debut = [], 0
    while debut < len(texte):
        fin = min(debut + taille, len(texte))
        morceaux.append(texte[debut:fin])
        debut = fin - chevauchement if fin < len(texte) else fin
    return morceaux


def chunks_article(article):
    """Renvoie la liste de chunks (texte + meta) d'un article."""
    id_article = article["arxiv_id"]
    pages = extraire_pages(telecharger_pdf(id_article))
    pages = couper_references(pages)

    chunks = []
    for num_page, texte in pages:
        texte = nettoyer(texte)
        for j, morceau in enumerate(decouper(texte), start=1):
            chunks.append({
                "id": f"{id_article}_p{num_page}_c{j}",
                "texte": morceau,
                "meta": {
                    "arxiv_id": id_article,
                    "titre": article["titre"],
                    "annee": article["annee"],
                    "section": "full_text",
                    "page": num_page,
                },
            })
    return chunks


if __name__ == "__main__":
    # Test sur FedAvg seulement
    chunks = chunks_article(corpus["1602.05629v4"])
    print(len(chunks), "chunks")
    print()
    print(chunks[0]["id"], chunks[0]["meta"])
    print(chunks[0]["texte"][:400])
    print()
    print(chunks[5]["id"])
    print(chunks[5]["texte"][:400])