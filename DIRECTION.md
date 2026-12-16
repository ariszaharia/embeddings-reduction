# Impartirea task-urilor

Date: **MOROCO** (dialect + topic) si **LaRoSeDa** (sentiment), incarcate cu `scripts/load_data.py`.

## Aris

**Modele**
1. **Word2Vec Romanian** (`Word2vec/nlpl_64`, skip-gram pe Romanian CoNLL17)
3. **Paraphrase-Multilingual-MiniLM** (`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`)

**Metoda de evaluare 2: Dimension Attribution Analysis** (*degrading* vs *improving* dimensions)
- Eliminam cate o singura dimensiune pe rand si vedem cum se schimba performanta.
- Dimensiunile la care performanta creste dupa eliminare sunt *degrading dimensions* (strica).
- Trasam curbe comparative: eliminam doar dimensiunile care strica vs. dimensiuni aleatorii vs. dimensiunile utile.

## Darius

**Modele**
2. **Romanian BERT** (`dumitrescustefan/bert-base-romanian-cased-v1`)
4. **Multilingual-E5-Large** (`intfloat/multilingual-e5-large`)

**Metoda de evaluare 1: Evaluare downstream la trunchiere** (*Last-K%*, *Random-K%*) vs. PCA 50%
- Eliminam 10%, 20%, ..., 90% din dimensiuni: ultimele dimensiuni (*Last-K%*) si dimensiuni aleatorii (*Random-K%*, media pe 10 rulari).
- Masuram performanta:
  - clasificare: Accuracy / Macro-F1 cu Logistic Regression;
  - retrieval / similaritate: nu am facut, pentru ca nu avem un set de retrieval in romana.
- Comparam taierea aleatorie la 50% cu reducerea prin PCA la 50%.

## Related Work (minim 5 articole + ce s-a facut pana acum)

Linkuri: `related_work.md`. Rezumate: `rezumate/`.

| Articol | Tema | Cine |
|---|---|---|
| Takeshita et al. (2025), *Randomly Removing 50% of Dimensions...* ([link](https://aclanthology.org/2025.emnlp-main.1410/)) | articolul de baza: eliminare aleatorie, dimensiuni care strica | Aris |
| Kovaleva et al. (2021), *BERT Busters* ([link](https://aclanthology.org/2021.findings-acl.300/)) | dimensiuni outlier in Transformers | Aris |
| Rudman et al. (2022), *IsoScore* ([link](https://aclanthology.org/2022.findings-acl.262/)) | cat de uniform e folosit spatiul de embeddings | Aris |
| Kusupati et al. (2022), *Matryoshka Representation Learning* ([link](https://arxiv.org/abs/2205.13147)) | embeddings antrenate ca sa poata fi trunchiate | Darius |
| Tsukagoshi & Sasano (2025), *Redundancy, Isotropy, and Intrinsic Dimensionality...* ([link](https://aclanthology.org/2025.findings-acl.1330/)) | redundanta si trunchierea embeddings-urilor | Darius |
| Dumitrescu et al. (2021), *LiRo* ([link](https://lirobenchmark.github.io/)) | benchmark pentru limba romana | Darius |

**Ce scrie fiecare, pentru fiecare articol al lui** (3-5 propozitii):
- ce problema au studiat;
- ce au facut (metoda, modele, date);
- ce rezultate au obtinut;
- ce legatura are cu proiectul nostru.

**Ce s-a facut pana acum** (paragraful de incheiere):
- Aris: analiza dimensiunilor (Takeshita, Kovaleva, Rudman).
- Darius: reducerea dimensionalitatii (Matryoshka, Tsukagoshi & Sasano) si resursele pentru romana (LiRo).
- Impreuna: ce lipseste si ce aducem noi (testam pe date in romana; articolul de baza a testat pe task-uri in engleza).

## Comun

- EDA pe date: `notebooks/eda/eda_moroco.ipynb` si `notebooks/eda/eda_laroseda.ipynb` (facute).
- Embedding-urile fiecarui model se salveaza in acelasi format, ca ambele metode de evaluare sa poata rula pe toate cele 4 modele.
