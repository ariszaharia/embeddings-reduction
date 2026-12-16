# Takeshita et al. (2025): articolul de bază

*Randomly Removing 50% of Dimensions in Text Embeddings has Minimal Impact on Retrieval and Classification Tasks*, EMNLP 2025
https://aclanthology.org/2025.emnlp-main.1410/

## Pe scurt

Dacă scoți la întâmplare jumătate din dimensiunile unui embedding de text, performanța scade surprinzător de puțin. Explicația autorilor nu este că modelele ar folosi prost spațiul. Explicația este că multe dimensiuni **strică** performanța, iar eliminarea aleatorie scoate și dimensiuni utile, și dimensiuni care strică, așa că efectele se compensează.

## Problema

Observația de pornire: după eliminarea a 50% din dimensiuni, performanța scade cu mai puțin de 10%. Autorii se întreabă de ce. Literatura propune trei explicații:
1. **Anizotropia:** vectorii stau adunați într-un con îngust, deci folosesc doar o parte din spațiu (vezi [Rudman et al.](rudman2022.md)).
2. **Redundanța:** dimensiunile sunt corelate între ele, deci aceeași informație apare de mai multe ori.
3. **Dimensiunile outlier:** câteva dimensiuni cu valori foarte mari domină, iar restul contează puțin (vezi [Kovaleva et al.](kovaleva2021.md)).

## Metoda

- **Modele:** 6, toate antrenate contrastiv: MPNet, Contriever, E5-large, E5-Mistral, Paraphrase-MiniLM și Sentence-T5.
- **Sarcini:** 26 în total, adică 14 de retrieval din BEIR și 12 de clasificare din MTEB.
- **Clasificarea** folosește protocolul MTEB:
  - 8 exemple pe clasă din train;
  - regresie logistică (`max_iter=100`);
  - 10 rulări;
  - acuratețe pe test.
- **Trunchierea** (experimentul principal, fără să se uite la ce conțin dimensiunile) se face în două feluri:
  - **last-K:** se scot ultimele K% dimensiuni;
  - **random-K:** se scot K% dimensiuni alese aleatoriu, cu media pe 10 rulări.
- **Raportare:** performanța relativă, adică scorul după eliminare împărțit la scorul cu toate dimensiunile.
- **Comparație** cu reducerea prin PCA la același număr de dimensiuni.
- **Testarea celor trei explicații:**
  - §3.1 și §3.2: măsoară izotropia (IsoScore, uniform loss) și redundanța (Corr Mean) pe checkpoint-uri din timpul antrenării și verifică dacă se corelează cu robustețea la trunchiere;
  - §3.3: compară eliminarea dimensiunilor outlier (abatere peste 3σ în embedding-ul mediu) cu eliminarea aceluiași număr de dimensiuni oarecare.
- **Analiza de atribuire (§4):**
  - se scoate **câte o singură dimensiune**, se reantrenează clasificatorul și se compară media pe sarcini cu scorul de referință;
  - dacă scorul crește fără dimensiunea respectivă, ea este **degrading**; altfel este **improving**;
  - pe baza acestei clasificări se fac încă două feluri de eliminare, comparate cu last-K și random-K (Fig. 5 și Fig. 12):
    - **doar degrading:** se scot doar dimensiunile degrading, în ordinea efectului;
    - **doar improving:** se scot doar dimensiunile improving;
  - se verifică și dacă aceleași dimensiuni sunt degrading pe mai multe seturi de date (Fig. 6).

## Rezultatele

- După eliminarea a 50% din dimensiuni se păstrează aproximativ **95% din performanță la clasificare** și **90% la retrieval**.
- Random-K la 50% dă rezultate comparabile cu PCA la 50%.
- **Niciuna dintre cele trei explicații nu ține:**
  - izotropia și redundanța nu se corelează puternic cu robustețea;
  - eliminarea outlierilor nu contează mai mult decât eliminarea altor dimensiuni.
- **Atribuirea:**
  - fiecare model are multe dimensiuni degrading; de exemplu, Contriever are 498 din 768 (65%) pe NanoBEIR;
  - dimensiunile degrading sunt răspândite uniform în vector, nu stau grupate la final.
- **Eliminare țintită:**
  - doar dimensiunile degrading: performanța crește sau scade foarte încet;
  - doar dimensiunile improving: performanța scade rapid;
  - random-K se situează între cele două curbe.
- **Pe mai multe seturi de date:** nicio dimensiune nu este degrading pe toate cele 13. Ce strică pe o sarcină ajută pe alta.

## Ce am reprodus noi

| Secțiunea din paper | Ce am făcut | Cine |
|---|---|---|
| Trunchiere last-K / random-K, PCA | `eval_trunchiere.ipynb` (context: [Matryoshka](kusupati2022.md), [Tsukagoshi & Sasano](tsukagoshi2025.md)) | Darius |
| §3.1 și §3.2 (izotropie, redundanță) | nu am reprodus (vezi [Rudman et al.](rudman2022.md) pentru IsoScore) | – |
| §3.3 (outlieri) | `eval_atribuire.ipynb` (vezi [Kovaleva et al.](kovaleva2021.md)) | Aris |
| §4 (atribuire, Fig. 4, 5, 6) | `eval_atribuire.ipynb` | Aris |
| Retrieval | nu am reprodus, pentru că nu avem un set de retrieval în română | – |

**Diferențe față de paper:**
- date în limba română: MOROCO (topic și dialect) și LaRoSeDa (sentiment), ambele din benchmark-ul [LiRo](dumitrescu2021.md);
- doar 3 sarcini, toate de clasificare;
- două dintre modele nu sunt antrenate contrastiv: Word2Vec (embeddings statice) și Romanian BERT (preantrenat doar prin MLM).

**Ce am obținut:**
- **Trunchiere:** la 50% random se păstrează 97–98,6% din performanță, la 50% last-K 96–99,2%, iar PCA la 50% păstrează aproximativ 100%.
- **Atribuire:** toate modelele au multe dimensiuni degrading, iar eliminarea lor crește performanța peste 100%.

  | Model | Degrading | Performanță relativă fără ele |
  |---|---|---|
  | Word2Vec | 32/100 | 103,0% |
  | MiniLM | 147/384 | 102,2% |
  | Romanian BERT | 223/768 | 105,9% |
  | E5 | 653/1024 | 104,5% |

  Eliminarea aceluiași număr de dimensiuni la întâmplare păstrează 98–99,4%.
- **Verificare mai strictă (extensie):** în paper, dimensiunile degrading sunt alese și evaluate pe același set de test. Noi le-am ales pe **validation** (MOROCO) și am măsurat pe **test**: fără ele, performanța rămâne peste 100% la toate modelele (Word2Vec 103,7%, MiniLM 101,0%, Romanian BERT 108,0%, E5 104,5%), față de 98,2–99,9% la eliminarea aceluiași număr de dimensiuni aleatorii. Deci câștigul nu vine din faptul că am ales dimensiunile pe test.
- **Pe mai multe sarcini:** dimensiunile degrading pe toate cele 3 sarcini apar cam cât ar fi de așteptat din întâmplare, ca în paper.
