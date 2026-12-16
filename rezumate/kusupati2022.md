# Kusupati et al. (2022): *Matryoshka Representation Learning*

*Matryoshka Representation Learning*, NeurIPS 2022
https://arxiv.org/abs/2205.13147

## Pe scurt

Dacă antrenezi modelul așa încât informația cea mai importantă să stea în primele dimensiuni, poți scurta embedding-ul doar tăind de la coadă. Ca la păpușile rusești: în vectorul mare se află unul mai mic, care funcționează și singur.

## Problema

Un embedding are de obicei o dimensiune fixă, deși unele sarcini ar putea folosi un vector mult mai mic. Autorii vor un singur vector care să funcționeze la mai multe dimensiuni, fără a antrena câte un model pentru fiecare.

## Metoda

- În timpul antrenării, pierderea este calculată **simultan pe mai multe prefixe** ale vectorului. De exemplu, la BERT: primele 12, 24, 48, 96, 192, 384 și 768 de dimensiuni.
- Astfel, modelul este obligat să pună informația cea mai importantă la început.
- Metoda este testată pe imagini (ResNet50, ViT), pe imagine și text (ALIGN) și pe text (BERT).
- Comparația se face, printre altele, cu modele antrenate separat pentru fiecare dimensiune, cu SVD și cu dimensiuni alese aleatoriu.

## Rezultatele

- Prefixele sunt **cel puțin la fel de bune** ca modelele antrenate separat la aceeași dimensiune.
- Pe ImageNet-1K: aceeași acuratețe la clasificare cu un embedding de **până la 14 ori mai mic**.
- La retrieval: accelerare reală de **până la 14 ori**.

## Legătura cu proiectul

În articol, tăierea ultimelor dimensiuni merge pentru că modelul a fost antrenat special pentru asta. Modelele noastre nu sunt antrenate așa. Am testat ce se întâmplă dacă le tăiem totuși ultimele 50% din dimensiuni (`eval_trunchiere.ipynb`):

| Model | MOROCO topic | MOROCO dialect | LaRoSeDa |
|---|---|---|---|
| Word2Vec | 96,1% | 94,3% | 97,9% |
| MiniLM | 97,4% | 99,0% | 99,8% |
| Romanian BERT | 100,3% | 99,2% | 97,4% |
| E5 | 99,1% | 99,7% | 98,7% |

*Performanță relativă: 100% înseamnă scorul cu toate dimensiunile.*

**Concluzie:** toate păstrează între 94% și 100% din performanță, deci trunchierea simplă poate funcționa și fără antrenare de tip Matryoshka, cel puțin la clasificare. Același lucru îl arată, pe engleză, [Tsukagoshi & Sasano](tsukagoshi2025.md), iar [Takeshita et al.](takeshita2025.md) oferă o explicație: multe dimensiuni chiar strică performanța, deci eliminarea lor nu costă mult.
