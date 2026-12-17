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

Datele se descarcă automat în `data/moroco/` și `data/laroseda/` la prima încărcare:

```python
from scripts.load_data import load_moroco, load_laroseda

moroco = load_moroco()
laroseda = load_laroseda()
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
- Retrieval / similaritate: nu am făcut, pentru că nu avem un set de retrieval în română.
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
| [notebooks/embeddings/embeddings_word2vec.ipynb](notebooks/embeddings/embeddings_word2vec.ipynb) | embeddings Word2Vec (Aris, local) |
| [notebooks/embeddings/embeddings_minilm.ipynb](notebooks/embeddings/embeddings_minilm.ipynb) | embeddings MiniLM (Aris, local) |
| [notebooks/embeddings/embeddings_robert.ipynb](notebooks/embeddings/embeddings_robert.ipynb) | embeddings Romanian BERT (Darius, Google Colab) |
| [notebooks/embeddings/embeddings_e5.ipynb](notebooks/embeddings/embeddings_e5.ipynb) | embeddings Multilingual-E5-Large (Darius, Google Colab) |
| [notebooks/eval/eval_trunchiere.ipynb](notebooks/eval/eval_trunchiere.ipynb) | metoda 1: stergerea dimensiunilor si PCA |
| [notebooks/eval/eval_atribuire.ipynb](notebooks/eval/eval_atribuire.ipynb) | metoda 2: dimension attribution analysis (protocolul din articol) |
| [notebooks/raport/figuri_raport.ipynb](notebooks/raport/figuri_raport.ipynb) | figurile din raport, făcute din `results/` |
| `results/` | tabelele și graficele evaluărilor |
| `figures/` | figurile din raport |

## Instalare (Windows)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install pandas numpy matplotlib ipykernel scikit-learn joblib threadpoolctl sentence-transformers torch gensim huggingface_hub
```

În VS Code: **Select Kernel → Python Environments → .venv**.

## Mod de lucru

- Embeddings-urile Word2Vec și MiniLM au fost generate local, iar cele Romanian BERT și E5 în Google Colab (GPU). Toate sunt pe Drive.
- Local, se pun în `data/embeddings/`. Tot folderul `data/` nu intră în git.
- Evaluările rulează local.
- Toate modelele folosesc același format, în `data/embeddings/`:
  - `<model>_<set>.npy` (de ex. `e5_moroco.npy`): toate textele setului, în ordinea din `load_data.py`;
  - `<set>_meta.csv`: etichetele, `split` și `seen_in_train`.
- Aceleași texte pentru toate modelele: MOROCO = textul știrii; LaRoSeDa = **doar `content`**, fără titlu (titlul trădează eticheta).
- Evaluare comună, în ambele metode: **protocolul MTEB, ca în articol**: 8 exemple pe etichetă din train (aceleași pentru toate modelele, seed 42), `LogisticRegression(max_iter=100)` fără `StandardScaler`, acuratețe pe test fără textele care apar și în train (`seen_in_train`), media pe 10 repetări, performanță relativă (% din scorul cu toate dimensiunile).

## Stadiu

- [x] Analiza exploratorie MOROCO
- [x] Analiza exploratorie LaRoSeDa
- [x] Related work
- [x] Generarea embeddings-urilor
- [x] Evaluarea 1: trunchiere și PCA
- [x] Evaluarea 2: atribuirea dimensiunilor
- [x] Raport preliminar
