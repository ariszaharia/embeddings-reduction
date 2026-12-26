# Reducerea dimensionalității embeddings-urilor pe date în română

Studiem cât se pot reduce embeddings-urile de text fără să scadă mult performanța, pe date în limba română. Punctul de plecare este articolul lui Takeshita et al. (2025), [*Randomly Removing 50% of Dimensions in Text Embeddings has Minimal Impact on Retrieval and Classification Tasks*](https://aclanthology.org/2025.emnlp-main.1410/).

**Echipa:** Zaharia Aris-Cristian și Sava Darius-Stefan.

## Drive

**Link Google Drive:** [embeddings-urile generate](https://drive.google.com/drive/folders/1rNqY00Xtl5gkb_wsgcDFB4gfmPOzF-XN?usp=drive_link)

Fișierele `.npy` de pe Drive se pun în `data/embeddings/`. Fișierele `moroco_meta.csv` și `laroseda_meta.csv` (etichetele) se obțin rulând [embeddings_word2vec.ipynb](notebooks/embeddings/embeddings_word2vec.ipynb), care merge în câteva minute pe CPU.

## Date

| Set | Conținut | Sarcină | Mărime (train / validation / test) | Sursă |
|---|---|---|---|---|
| MOROCO | texte în dialect moldovenesc și românesc | dialect (2 clase), topic (6 clase) | 21.719 / 5.921 / 5.924 | [GitHub](https://github.com/butnaruandrei/MOROCO) |
| LaRoSeDa | recenzii de produse | sentiment (pozitiv / negativ) | 12.000 / – / 3.000 | [GitHub](https://github.com/ancatache/LaRoSeDa) |
| XQuAD (ro) | întrebări pe paragrafe din Wikipedia | retrieval (întrebare → paragraf) | 1.190 întrebări, 240 de paragrafe | [GitHub](https://github.com/google-deepmind/xquad) |
| Lizibilitate | fragmente din literatura română, comparate pe perechi de 70 de participanți | regresie: cât de ușor e textul (scor Bradley–Terry) | 200 de texte, 3.069 de comparații | datele profesoarei, nepublice |

Datele se descarcă automat în `data/moroco/`, `data/laroseda/` și `data/xquad/` la prima încărcare:

```python
from scripts.load_data import load_moroco, load_laroseda, load_xquad, load_readability

moroco = load_moroco()
laroseda = load_laroseda()
corpus, queries = load_xquad()   # paragrafele și întrebările (doc_id = paragraful corect)
texts, pairs = load_readability()   # doar local: fișierele se pun manual în data/readability/
```

De reținut pentru LaRoSeDa:
- titlurile trădează adesea eticheta, deci folosim doar `content`;
- conținutul este cu litere mici și aproape fără diacritice;
- licența din repository-ul autorilor permite doar utilizarea necomercială (CC BY-NC-SA 4.0).

## Modele

| Model | Identificator | Dimensiuni | Responsabil |
|---|---|---|---|
| Word2Vec Romanian | `Word2vec/nlpl_64` (skip-gram, Romanian CoNLL17) | 100 | Aris |
| Paraphrase-Multilingual-MiniLM | `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | 384 | Aris |
| Romanian BERT | `dumitrescustefan/bert-base-romanian-cased-v1` | 768 | Darius |
| Multilingual-E5-Large | `intfloat/multilingual-e5-large` | 1024 | Darius |

## Metode de evaluare

**1. Evaluare downstream la trunchiere (Darius)**
- Eliminăm 10%, 20%, …, 90% din dimensiuni: ultimele (*Last-K%*) sau aleatorii (*Random-K%*, media pe 10 rulări).
- Clasificare: Accuracy și Macro-F1 cu Logistic Regression.
- Retrieval: XQuAD în română, cu nDCG@10. Același set de dimensiuni e șters din întrebări și din paragrafe.
- Comparăm eliminarea aleatorie a 50% cu reducerea prin PCA la 50%.

**2. Dimension Attribution Analysis (Aris)**
- Eliminăm câte o dimensiune și măsurăm cum se schimbă performanța.
- *Degrading dimensions* sunt cele fără de care performanța crește.
- Comparăm eliminarea acestora cu eliminarea aleatorie și cu eliminarea dimensiunilor utile.

## Structura proiectului

| Fișier | Conținut |
|---|---|
| [related_work.md](related_work.md) | linkuri către articole |
| [rezumate/](rezumate/) | rezumatele articolelor, câte unul pe articol |
| [scripts/load_data.py](scripts/load_data.py) | încărcarea datelor |
| [notebooks/eda/eda_moroco.ipynb](notebooks/eda/eda_moroco.ipynb) | analiza exploratorie MOROCO |
| [notebooks/eda/eda_laroseda.ipynb](notebooks/eda/eda_laroseda.ipynb) | prezentarea și analiza LaRoSeDa |
| [notebooks/eda/eda_lizibilitate.ipynb](notebooks/eda/eda_lizibilitate.ipynb) | datele de lizibilitate: scorul Bradley–Terry, cât de stabil e |
| [notebooks/embeddings/embeddings_word2vec.ipynb](notebooks/embeddings/embeddings_word2vec.ipynb) | embeddings Word2Vec (Aris, local) |
| [notebooks/embeddings/embeddings_minilm.ipynb](notebooks/embeddings/embeddings_minilm.ipynb) | embeddings MiniLM (Aris, local) |
| [notebooks/embeddings/embeddings_robert.ipynb](notebooks/embeddings/embeddings_robert.ipynb) | embeddings Romanian BERT (Darius, Google Colab) |
| [notebooks/embeddings/embeddings_e5.ipynb](notebooks/embeddings/embeddings_e5.ipynb) | embeddings Multilingual-E5-Large (Darius, Google Colab) |
| [notebooks/eval/clasificare/eval_trunchiere.ipynb](notebooks/eval/clasificare/eval_trunchiere.ipynb) | clasificare, metoda 1: stergerea dimensiunilor si PCA |
| [notebooks/eval/clasificare/eval_atribuire.ipynb](notebooks/eval/clasificare/eval_atribuire.ipynb) | clasificare, metoda 2: dimension attribution analysis (protocolul din articol) |
| [notebooks/eval/retrieval/eval_atribuire.ipynb](notebooks/eval/retrieval/eval_atribuire.ipynb) | retrieval (XQuAD, nDCG@10), metoda 2: atribuire, outlieri |
| [notebooks/eval/lizibilitate/eval_atribuire.ipynb](notebooks/eval/lizibilitate/eval_atribuire.ipynb) | lizibilitate (regresie, Spearman), metoda 2: atribuire, comparația între sarcini |
| `results/` | tabelele și toate graficele (EDA, evaluări, raport) |

## Instalare (Windows)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install pandas numpy matplotlib ipykernel scikit-learn joblib threadpoolctl sentence-transformers torch gensim huggingface_hub
```

În VS Code: **Select Kernel → Python Environments → .venv**.

## Mod de lucru

Word2Vec și MiniLM le-am rulat local, iar Romanian BERT și E5 în Google Colab, pentru că acolo aveam GPU. Embedding-urile rezultate sunt toate pe Drive și trebuie puse în `data/embeddings/` (folderul `data/` nu e pus în git). Evaluările le-am rulat local.

Ca să putem compara modelele între ele, am salvat totul la fel:
- `<model>_<set>.npy` (de ex. `e5_moroco.npy`) are toate textele setului, în aceeași ordine ca în `load_data.py`;
- `<set>_meta.csv` are etichetele, `split` și `seen_in_train`.

Toate modelele primesc aceleași texte. La MOROCO e textul știrii, iar la LaRoSeDa doar `content`, fără titlu, pentru că din titlu se vede de multe ori eticheta.

Pentru evaluare am folosit protocolul MTEB, ca în articol: luăm 8 exemple pe etichetă din train (aceleași pentru toate modelele, seed 42), antrenăm o `LogisticRegression(max_iter=100)` și calculăm acuratețea pe test, fără textele care apar și în train. Repetăm de 10 ori și facem media. La final raportăm cât la sută din scorul cu toate dimensiunile mai rămâne.
