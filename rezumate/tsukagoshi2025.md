# Tsukagoshi & Sasano (2025): *Redundanță și reducerea embedding-urilor*

*Redundancy, Isotropy, and Intrinsic Dimensionality of Prompt-based Text Embeddings*, Findings of ACL 2025
https://aclanthology.org/2025.findings-acl.1330/

## Pe scurt

Embedding-urile de text sunt foarte redundante. Fără nicio reantrenare, poți păstra doar primul sfert din dimensiuni și pierzi foarte puțin, mai ales la clasificare.

## Problema

Modelele de embedding bazate pe *prompt* produc vectori cu mii de dimensiuni, costisitori de stocat și de folosit. Autorii studiază cât pot fi reduși acești vectori fără reantrenare și dacă toate sarcinile tolerează la fel reducerea.

## Metoda

- **Reducerea:** se păstrează doar primele *d* dimensiuni, fără antrenare specială de tip [Matryoshka](kusupati2022.md). Ca verificare, se încearcă și dimensiuni alese aleatoriu, PCA, UMAP și Isomap.
- **Sarcini**, din MTEB, în engleză: clasificare, clustering, retrieval și similaritate semantică (STS).
- **Modele**, printre altele: gte-Qwen2 (3.584 de dimensiuni), E5-mistral (4.096) și mE5-large-instruct (1.024).
- **Pentru a explica rezultatele** măsoară:
  - dimensionalitatea intrinsecă: de câte dimensiuni ar fi de fapt nevoie ca să descrii datele;
  - izotropia ([IsoScore](rudman2022.md)): cât de uniform e folosit spațiul.

## Rezultatele

- Cu **primele 25%** din dimensiuni, performanța scade foarte puțin.
- **Clasificarea** rezistă cel mai bine. De exemplu, gte-Qwen2 obține un scor de 76,34 cu doar 2 dimensiuni, peste cele 75,69 ale lui E5-large cu 1.024.
- **Clusteringul** rezistă și el bine, iar **retrieval și STS** scad mai repede.
- Embedding-urile pentru clasificare și clustering au dimensionalitate intrinsecă și izotropie mai mici, ceea ce sugerează că sunt mai redundante.

## Legătura cu proiectul

Este articolul cel mai apropiat de metoda 1: trunchiere, comparată cu eliminarea aleatorie și cu PCA. Vedem un efect asemănător pe română. Păstrând doar primele 30% din dimensiuni (`eval_trunchiere.ipynb`):

| Model | MOROCO topic | MOROCO dialect | LaRoSeDa |
|---|---|---|---|
| Word2Vec | 85,6% | 94,0% | 95,4% |
| MiniLM | 95,9% | 97,5% | 98,4% |
| Romanian BERT | 99,4% | 99,5% | 97,0% |
| E5 | 97,0% | 100,0% | 98,2% |

*Performanță relativă: 100% înseamnă scorul cu toate dimensiunile.*

**Concluzii:**
- MiniLM, Romanian BERT și E5 păstrează **cel puțin 95%** pe toate cele trei sarcini.
- **Word2Vec** este mai sensibil, mai ales la MOROCO topic (86%), sarcina cu cele mai multe clase.
- **Diferențe față de articol:** datele sunt în română, avem doar clasificare și modelele noastre nu sunt bazate pe *prompt*.
