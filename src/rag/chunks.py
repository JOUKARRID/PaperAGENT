from src.rag.corpus import corpus

chunks = []
for id_article, article in corpus.items():
    chunk = {
        "id": id_article + "_abs",
        "texte": article["titre"] + ". " + article["resume"].replace("\n", " "),
        "meta": {
            "arxiv_id": id_article,
            "titre": article["titre"],
            "annee": article["annee"],
            "section": "abstract",
        },
    }
    chunks.append(chunk)

if __name__ == "__main__":
    print(len(chunks), "chunks")
    print()
    print(chunks[0]["id"])
    print(chunks[0]["meta"])
    print(chunks[0]["texte"][:300], "...")