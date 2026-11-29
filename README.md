# Agent de veille scientifique arXiv

Un agent qui, à partir d'une question de recherche, cherche des articles sur arXiv, les télécharge, les indexe, les lit, contrôle ses affirmations, puis rédige une mini-revue de littérature où chaque phrase renvoie à un passage réel d'un article (article + page).

Thème de démonstration : *l'apprentissage fédéré face aux données non-IID*.

## Ce que fait l'agent

```
Question de recherche
   -> Planification (le LLM propose sous-questions + requêtes arXiv)
   -> Recherche sur l'API arXiv (avec cache)
   -> Téléchargement des PDF, nettoyage, découpage en chunks avec métadonnées
   -> Indexation : embeddings (Chroma) + BM25
   -> Lecture : recherche hybride (RRF) puis réponse avec citations numérotées
   -> Couverture insuffisante ? Reformulation des requêtes (3 itérations max)
   -> Contrôle automatique de chaque phrase par un juge LLM
   -> Mini-revue avec références [arXiv:id, p.X]
```

Le LLM propose, le code contrôle : limites d'itérations, plafond de résultats arXiv, validation du JSON, vérification que chaque citation existe, sauvegarde de l'état pour reprendre après une panne.

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/Mac : source .venv/bin/activate
pip install -r requirements.txt
```

Copie `.env.example` vers `.env` et renseigne ta clé :

```
GROQ_API_KEY=ta_cle_ici
GROQ_MODEL=openai/gpt-oss-120b
```

Le LLM est appelé par une seule fonction (`src/rag/llm.py`, API compatible OpenAI) : changer de fournisseur ne demande de modifier que ce fichier.

## Lancement

```bash
streamlit run app.py
```

Choisis la langue de la revue (français ou anglais), saisis la question et clique sur « Lancer ». La première recherche prend quelques minutes (téléchargement des PDF et calcul des embeddings). Les recherches passées sont dans la barre latérale.

Autres commandes (depuis la racine du projet) :

```bash
python -m src.rag.rag              # RAG seul, questions d'exemple
python -m src.agent.agent          # agent en ligne de commande
python -m eval.run_eval            # Recall@k et MRR
python -m eval.test_abstention     # questions pièges
```

## Structure

```
app.py                  interface Streamlit
src/rag/                brique RAG (arXiv, PDF, chunks, index, hybride, LLM)
src/agent/              agent (état, plan, boucle, juge, revue, journal)
eval/                   jeu de test (questions.json) et scripts d'évaluation
data/                   cache (PDF, index, état) : non versionné
```

## Évaluation

Jeu de test : 23 questions de recherche (factuelles, paraphrases, termes exacts, comparaisons) et 4 questions pièges, écrit sur un corpus de 14 articles. Le score est calculé au niveau de l'article (la bonne source est-elle dans les 5 premiers résultats ?).

| Méthode | Recall@5 | MRR |
|---|---|---|
| Dense (embeddings) | [0.92] | [0.72] |
| BM25 | [0.81] | [0.55] |
| Hybride (RRF) | [0.88] | [0.64] |

- **Abstention** : [4/4] questions pièges correctement refusées (« Information non trouvée dans les sources »).
- **Contrôle des phrases** : sur une revue de test, [16 phrases confirmées, 4 partielles, 0 retirée sur 20].
- **Coût** : environ 2 à 3 s par appel de lecture (journal des appels).

Observation : sur ce petit jeu de test, la recherche dense seule fait au moins aussi bien que l'hybride. BM25 est meilleur uniquement sur les termes exacts (MRR 0.62 contre 0.53 pour le dense).

## Limites connues

- Petit jeu de test (23 questions), sources attendues non toutes vérifiées à la main.
- Le juge LLM n'a pas été contrôlé manuellement : il peut être trop indulgent (par exemple sur des passages qui ne font que mentionner une méthode). Les verdicts sont indicatifs.
- Les citations pointent parfois vers un article qui mentionne une méthode au lieu de l'article original.
- Recherche et embeddings en anglais (modèle `all-MiniLM-L6-v2`) : seul le texte généré peut être en français.
- Résultats variables d'un lancement à l'autre (le plan du LLM change).
- PDF scannés non gérés, formules mal extraites, mise en page à deux colonnes parfois mélangée.
- L'évaluation de la recherche est au niveau de l'article, pas du chunk.

## Pistes d'amélioration

- Contrôle manuel d'un échantillon pour mesurer l'erreur du juge.
- Vérification par extrait : le juge recopie la phrase du passage, le code vérifie qu'elle existe.
- Reclassement par cross-encoder, pondération du dense dans la fusion RRF.
- Évaluation au niveau du chunk, jeu de test plus large.
- Détection automatique de la langue.

## Auteur

Mohammed Joukarrid, [www.linkedin.com/in/joukarrid-mohammed-915711355] · Dépôt : [https://github.com/JOUKARRID/PaperAGENT.git]
