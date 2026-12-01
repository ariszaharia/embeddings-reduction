# Impartirea task-urilor

Date: **MOROCO** (dialect + topic) si **LaRoSeDa** (sentiment), incarcate cu `scripts/load_data.py`.

## Aris

**Modele**
1. **Word2Vec Romanian** (`cc.ro.300.vec` / CoNLL17 Romanian Word2Vec)
3. **Paraphrase-Multilingual-MiniLM** (`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`)

**Metoda de evaluare 2: Dimension Attribution Analysis** (*degrading* vs *improving* dimensions)
- Eliminam cate o singura dimensiune pe rand si vedem cum se schimba performanta.
- Dimensiunile la care performanta creste dupa eliminare sunt *degrading dimensions* (strica).
- Trasam curbe comparative: eliminam doar dimensiunile care strica vs. dimensiuni aleatorii vs. dimensiunile utile.

## Coleg

**Modele**
2. **Romanian BERT** (`dumitrescustefan/bert-base-romanian-cased-v1`)
4. **Multilingual-E5-Large** (`intfloat/multilingual-e5-large`)

**Metoda de evaluare 1: Evaluare downstream la trunchiere** (*Last-K%*, *Random-K%*) vs. PCA 50%
- Eliminam 10%, 20%, ..., 90% din dimensiuni: ultimele dimensiuni (*Last-K%*) si dimensiuni aleatorii (*Random-K%*, media pe 10 rulari).
- Masuram performanta:
  - clasificare: Accuracy / Macro-F1 cu Logistic Regression;
  - retrieval / similaritate: nDCG@10 / Spearman.
- Comparam taierea aleatorie la 50% cu reducerea prin PCA la 50%.

## Comun

- EDA pe date: `notebooks/eda_moroco.ipynb` (facut).
- Embedding-urile fiecarui model se salveaza in acelasi format, ca ambele metode de evaluare sa poata rula pe toate cele 4 modele.
