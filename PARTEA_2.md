# Partea a 2-a: ce am făcut și ce mai e de făcut

Pe scurt: Aris a terminat atribuirea pe toate cele trei sarcini noi pentru Word2Vec și MiniLM. Ca să terminăm, mai trebuie embedding-urile BERT și E5 (Darius), trunchierea pe sarcinile noi (Darius) și o ultimă rulare a atribuirii pe toate cele 4 modele (Aris).

## Ce s-a schimbat față de midterm

1. **MOROCO fără diacritice.** Profesoara ne-a cerut să rezolvăm problema cu diacriticele: doar din felul în care sunt scrise (ş/ș, î/â), un model ghicea dialectul în 70% din cazuri. Acum folosim `load_moroco(remove_diacritics=True)`. După normalizare, modelul pe diacritice ajunge la 54,1%, cât ghicitul, iar cel pe cuvinte rămâne la ~91%. Detalii în `eda_moroco.ipynb`, secțiunea 8.
2. **Retrieval pe XQuAD (ro).** 1.190 de întrebări și 240 de paragrafe din Wikipedia, cu metrica nDCG@10, ca în paper.
3. **Lizibilitate (bonusul de 0,5).** Datele de la profesoară: 200 de fragmente din literatura română, comparate pe perechi de 70 de participanți. Din perechi calculăm un scor de ușurință pentru fiecare text (Bradley–Terry). E o sarcină de regresie, măsurată cu Spearman.
   - Datele **nu sunt publice** și nu le punem pe GitHub.
   - Sunt local în `data/readability/`. Pe Drive le pune Aris în `embeddings-reduction/readability/`: doar `plan_participanti.csv` și `experiment_answers_rows.csv`, fără chestionarul cu date personale.

## Ce a făcut Aris

| Ce | Unde |
|---|---|
| Încărcarea datelor: `load_moroco(remove_diacritics=True)`, `load_xquad()`, `load_readability()` | `scripts/load_data.py` |
| EDA: secțiunea 8 la MOROCO (normalizarea) și EDA-ul pentru lizibilitate | `notebooks/eda/` |
| Embedding-uri Word2Vec și MiniLM: MOROCO fără diacritice, XQuAD, lizibilitate | `notebooks/embeddings/` și Drive |
| Atribuirea pe retrieval | `notebooks/eval/retrieval/eval_atribuire.ipynb` |
| Atribuirea pe lizibilitate, plus comparația dimensiunilor degrading între sarcini | `notebooks/eval/lizibilitate/eval_atribuire.ipynb` |
| `notebooks/eval/` împărțit în `clasificare/`, `retrieval/`, `lizibilitate/` | |

Ce am găsit până acum, pe Word2Vec și MiniLM:
- **Retrieval:** există dimensiuni degrading, dar câștigul e mic și nu se păstrează pe alte întrebări (MiniLM).
- **Lizibilitate:**
  - Embedding-urile prezic dificultatea mai slab decât lungimea textului: Spearman 0,24 și 0,39, față de 0,65.
  - Fără dimensiunile degrading, scorul crește foarte mult pe aceleași texte, dar pe alți autori e mai rău decât dacă ștergi la întâmplare. Cu 200 de texte, atribuirea învață zgomotul.
- **Între sarcini:** dimensiunile degrading de la clasificare, retrieval și lizibilitate se suprapun cam cât din întâmplare. Asta răspunde la întrebarea din raport (1.7): „degrading” ține de sarcină, nu de dimensiune.

## Ce are de făcut Darius

### 1. Embedding-urile BERT și E5

Întâi `git pull`. În `embeddings_robert.ipynb` și `embeddings_e5.ipynb`:

**a) MOROCO fără diacritice**
- schimbă `moroco = load_moroco()` în `moroco = load_moroco(remove_diacritics=True)`;
- **șterge de pe Drive** `robert_moroco.npy` și `e5_moroco.npy` înainte să rulezi, altfel notebook-ul le sare („exista deja”);
- LaRoSeDa rămâne la fel, nu trebuie refăcut.

**b) XQuAD.** Adaugă o secțiune ca în `embeddings_minilm.ipynb` (secțiunea 5):
```python
from scripts.load_data import load_xquad
corpus, queries = load_xquad()   # se descarcă singur
```
- salvezi `robert_xquad_corpus.npy`, `robert_xquad_queries.npy`, `e5_xquad_corpus.npy`, `e5_xquad_queries.npy`;
- **la E5:** `"passage: "` în fața paragrafelor și `"query: "` în fața întrebărilor;
- la BERT: aceeași pregătire ca la MOROCO (ș/ț cu virgulă), fără prefixe.

**c) Lizibilitate.** Adaugă o secțiune ca în `embeddings_minilm.ipynb` (secțiunea 6). În Colab, datele se iau de pe Drive:
```python
from scripts.load_data import load_readability
texts, pairs = load_readability(path="/content/drive/MyDrive/embeddings-reduction/readability")
```
- salvezi `robert_readability.npy` și `e5_readability.npy`, câte un rând pentru fiecare text, în ordinea din `texts`;
- **la E5:** `"query: "` în față, ca la clasificare.

**d)** Urcă pe Drive toate fișierele noi (2 MOROCO, 4 XQuAD, 2 lizibilitate).

### 2. Trunchierea

- **Clasificare:** după ce ai noile `*_moroco.npy`, rulezi din nou `notebooks/eval/clasificare/eval_trunchiere.ipynb` pe toate cele 4 modele.
- **Retrieval (nou):** `notebooks/eval/retrieval/eval_trunchiere.ipynb`.
  - Ca la clasificare: 10–90% șterse (random-K, media pe 10 rulări, și last-K), plus PCA la 50%. Măsori nDCG@10 relativ.
  - Funcțiile `ndcg10` și `score` le iei din `retrieval/eval_atribuire.ipynb`, ca să măsurăm la fel.
  - Ștergi aceleași dimensiuni din întrebări și din paragrafe. La PCA, îl înveți pe documente și întrebări împreună.
- **Lizibilitate (nou):** `notebooks/eval/lizibilitate/eval_trunchiere.ipynb`.
  - La fel, dar cu Spearman.
  - Funcțiile `cv_spearman` și `score` și alegerea lui `alpha` le iei din `lizibilitate/eval_atribuire.ipynb`.
  - La PCA, îl înveți doar pe partea de antrenare din fiecare fold, ca să nu vadă textele de test.

## După ce termină Darius (Aris)

1. Descarcă fișierele noi de pe Drive în `data/embeddings/`.
2. Rulează din nou, pe toate cele 4 modele:
   - `clasificare/eval_atribuire.ipynb` (acum fără diacritice; rezultatele din `results/atribuire_*` sunt încă cele vechi);
   - `retrieval/eval_atribuire.ipynb`;
   - `lizibilitate/eval_atribuire.ipynb`, ultimul, pentru că folosește rezultatele celorlalte două.
3. Commit și push.

## Împreună

- **De confirmat cu profesoara:** la perechi, litera aleasă înseamnă textul **mai ușor**? Din date pare că da: textul ales e mai scurt în 66% din perechi și e înțeles mai bine la grilă. Dacă e invers, se schimbă un singur parametru: `load_readability(chosen_is_easier=False)`.
- Raportul și prezentarea pentru partea a 2-a: retrieval, normalizarea diacriticelor, lizibilitatea și comparația între sarcini.
