# Reducerea dimensionalității embeddings-urilor pe date în română

Studiem cât se pot reduce embeddings-urile de text fără să scadă mult performanța, pe date în limba română. Punctul de plecare este articolul lui Takeshita et al. (2025), [*Randomly Removing 50% of Dimensions in Text Embeddings has Minimal Impact on Retrieval and Classification Tasks*](https://aclanthology.org/2025.emnlp-main.1410/).

**Echipa:** Aris și Darius.

## Drive

**Link Google Drive:** _(de adăugat)_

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
- titlurile trădează adesea eticheta, deci folosim `content` sau raportăm ambele variante;
- conținutul este cu litere mici și aproape fără diacritice;
- licența din repository-ul autorilor permite doar utilizarea necomercială (CC BY-NC-SA 4.0).

## Modele

| Model | Identificator | Dimensiuni | Responsabil |
|---|---|---|---|
| Word2Vec Romanian | `cc.ro.300.vec` (fastText) sau CoNLL17 Word2Vec, de ales | 300 pentru `cc.ro.300` | Aris |
| Paraphrase-Multilingual-MiniLM | `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | 384 | Aris |
| Romanian BERT | `dumitrescustefan/bert-base-romanian-cased-v1` | 768 | Darius |
| Multilingual-E5-Large | `intfloat/multilingual-e5-large` | 1024 | Darius |

## Metode de evaluare

**1. Evaluare downstream la trunchiere (Darius)**
- Eliminăm 10%, 20%, …, 90% din dimensiuni: ultimele (*Last-K%*) sau aleatorii (*Random-K%*, media pe 10 rulări).
- Clasificare: Accuracy și Macro-F1 cu Logistic Regression.
- Retrieval / similaritate: nDCG@10 și Spearman.
- Comparăm eliminarea aleatorie a 50% cu reducerea prin PCA la 50%.

**2. Dimension Attribution Analysis (Aris)**
- Eliminăm câte o dimensiune și măsurăm cum se schimbă performanța.
- *Degrading dimensions* sunt cele fără de care performanța crește.
- Comparăm eliminarea acestora cu eliminarea aleatorie și cu eliminarea dimensiunilor utile.

## Structura proiectului

| Fișier | Conținut |
|---|---|
| [DIRECTION.md](DIRECTION.md) | împărțirea task-urilor |
| [related_work.md](related_work.md) | linkuri către articole |
| [scripts/load_data.py](scripts/load_data.py) | încărcarea datelor |
| [notebooks/eda/eda_moroco.ipynb](notebooks/eda/eda_moroco.ipynb) | analiza exploratorie MOROCO |
| [notebooks/eda/eda_loroseda.ipynb](notebooks/eda/eda_loroseda.ipynb) | prezentarea și analiza LaRoSeDa |
| [notebooks/embeddings/embeddings_word2vec.ipynb](notebooks/embeddings/embeddings_word2vec.ipynb) | embeddings Word2Vec (Aris, local) |
| [notebooks/embeddings/embeddings_minilm.ipynb](notebooks/embeddings/embeddings_minilm.ipynb) | embeddings MiniLM (Aris, Google Colab sau local) |
| [notebooks/embeddings/embeddings_robert_colab.ipynb](notebooks/embeddings/embeddings_robert_colab.ipynb) | embeddings Romanian BERT (Darius, Google Colab) |
| [notebooks/embeddings/embeddings_e5_colab.ipynb](notebooks/embeddings/embeddings_e5_colab.ipynb) | embeddings Multilingual-E5-Large (Darius, Google Colab) |
| [notebooks/eval/eval_trunchiere.ipynb](notebooks/eval/eval_trunchiere.ipynb) | metoda 1: stergerea dimensiunilor si PCA |
| [notebooks/eval/eval_atribuire.ipynb](notebooks/eval/eval_atribuire.ipynb) | metoda 2: dimension attribution analysis (protocolul din articol) |
| `results/` | tabelele și graficele evaluărilor |

## Instalare (Windows)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install pandas numpy matplotlib ipykernel
```

În VS Code: **Select Kernel → Python Environments → .venv**.

## Mod de lucru

- Embeddings-urile se generează în Google Colab (GPU) și se pun în Drive.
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
- [ ] Related work
- [ ] Generarea embeddings-urilor
- [ ] Evaluarea 1: trunchiere și PCA
- [ ] Evaluarea 2: atribuirea dimensiunilor
- [ ] Raport final
