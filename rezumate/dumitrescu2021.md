# Dumitrescu et al. (2021): *LiRo*

*LiRo: Benchmark and Leaderboard for Romanian Language Tasks*, NeurIPS 2021 Datasets and Benchmarks
https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/hash/5f93f983524def3dca464469d2cf9f3e-Abstract-round1.html

## Pe scurt

LiRo adună într-un singur loc seturi de date și sarcini pentru limba română, ca modelele să poată fi comparate pe aceleași teste. Cele două seturi de date ale noastre, MOROCO și LaRoSeDa, fac parte din el.

## Problema

Pentru engleză există benchmark-uri standard precum GLUE, dar resursele pentru română erau împrăștiate, iar modelele erau greu de comparat între ele.

## Metoda

- Autorii construiesc un benchmark open-source, cu **leaderboard public** pentru fiecare set de date.
- **10 sarcini:**
  - clasificare după topic (MOROCO) și analiza sentimentului (LaRoSeDa);
  - NER, traducere, *POS tagging*, *dependency parsing*;
  - modelare a limbajului, *question answering*, similaritate semantică;
  - măsurarea biasului de gen în embedding-uri.
- **3 seturi de date noi:** RO-STS și XQuAD-ro (traduse din engleză) și Wiki-ro (din Wikipedia în română).

## Rezultatele

- Fiecare sarcină primește metrici și un scor de referință. De exemplu, la MOROCO topic: **88,03 Macro-F1**.
- La similaritate semantică (RO-STS), **Romanian BERT depășește mBERT**: Pearson 0,79 față de 0,77 la variantele *cased*.
- La *question answering* (XQuAD-ro, *zero-shot*), XLM-R Large depășește mBERT: F1 83,56 față de 72,69.

## Legătura cu proiectul

- Lucrăm pe **resurse standard pentru română**: ambele seturi de date ale noastre sunt în LiRo, iar Romanian BERT este printre modelele folosite de autori.
- Proiectul nostru repetă pe aceste date experimentele din [Takeshita et al.](takeshita2025.md), care fuseseră făcute doar pe engleză.
- LiRo compară modele după performanță, dar **nu studiază de câte dimensiuni au nevoie embedding-urile**. Aceasta este întrebarea pe care o punem noi.
- Scorurile din LiRo **nu sunt direct comparabile cu ale noastre**: noi antrenăm doar o regresie logistică pe embedding-uri, cu 8 exemple pe clasă.
