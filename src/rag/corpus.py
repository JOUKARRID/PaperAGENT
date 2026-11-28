# Pourquoi plusieurs requêtes ? Une seule requête a raté FedAvg, FedProx et SCAFFOLD.
#  En variant les mots-clés,
#  on couvre mieux le sujet. C'est ce que l'agent fera tout seul plus tard.

from src.rag.arxiv_client_test import rechercher_arxiv

requetes = [
    ("all:federated learning AND all:non-IID", 3),
    ("ti:FedProx", 3),
    ("ti:SCAFFOLD AND all:federated", 3),
    ('ti:"Communication-Efficient Learning of Deep Networks from Decentralized Data"', 1),
    ("all:federated learning AND all:client drift", 3),
    ('ti:"Federated Optimization in Heterogeneous Networks"', 1),
]

corpus = {}
for requete, n in requetes:
    for article in rechercher_arxiv(requete, n):
        corpus[article["arxiv_id"]] = article

if __name__ == "__main__":
    for id_article, article in corpus.items():
        print(id_article, article["annee"], article["titre"])
    print(len(corpus), "articles uniques")