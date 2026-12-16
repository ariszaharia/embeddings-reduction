# Related Work: linkuri

1. **Takeshita et al. (2025)**, *Randomly Removing 50% of Dimensions in Text Embeddings has Minimal Impact on Retrieval and Classification Tasks*, EMNLP 2025 (articolul de bază)
   - ACL Anthology: https://aclanthology.org/2025.emnlp-main.1410/
   - Cod: https://sotaro.io/papers/trunbed

2. **Kusupati et al. (2022)**, *Matryoshka Representation Learning*, NeurIPS 2022
   - NeurIPS: https://proceedings.neurips.cc/paper_files/paper/2022/hash/c32319f4868da7613d78af9993100e42-Abstract.html
   - arXiv: https://arxiv.org/abs/2205.13147

3. **Kovaleva et al. (2021)**, *BERT Busters: Outlier Dimensions that Disrupt Transformers*, Findings of ACL-IJCNLP 2021
   - ACL Anthology: https://aclanthology.org/2021.findings-acl.300/
   - arXiv: https://arxiv.org/abs/2105.06990

4. **Rudman et al. (2022)**, *IsoScore: Measuring the Uniformity of Embedding Space Utilization*, Findings of ACL 2022
   - ACL Anthology: https://aclanthology.org/2022.findings-acl.262/
   - arXiv: https://arxiv.org/abs/2108.07344

5. **Tsukagoshi & Sasano (2025)**, *Redundancy, Isotropy, and Intrinsic Dimensionality of Prompt-based Text Embeddings*, Findings of ACL 2025
   - ACL Anthology: https://aclanthology.org/2025.findings-acl.1330/
   - arXiv: https://arxiv.org/abs/2506.01435

6. **Dumitrescu et al. (2021)**, *LiRo: Benchmark and Leaderboard for Romanian Language Tasks*, NeurIPS 2021 Datasets and Benchmarks
   - NeurIPS: https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/hash/5f93f983524def3dca464469d2cf9f3e-Abstract-round1.html
   - Proiect: https://lirobenchmark.github.io/

# Rezumate

## Aris: analiza dimensiunilor

### Takeshita et al. (2025): articolul de bază

**Problema.** Autorii pornesc de la o observație surprinzătoare: dacă dintr-un embedding de text se elimină la întâmplare până la 50% din dimensiuni, performanța scade cu mai puțin de 10%. Ei se întreabă de ce se întâmplă asta și dacă înseamnă că modelele își folosesc ineficient spațiul de reprezentare.

**Metoda.** Studiul acoperă 6 modele antrenate contrastiv (MPNet, Contriever, E5-large, E5-Mistral, Paraphrase-MiniLM, Sentence-T5) și 26 de sarcini: 14 de retrieval din BEIR și 12 de clasificare din MTEB. Dimensiunile sunt eliminate în două feluri: ultimele K% (*last-K*) sau K% alese aleatoriu (*random-K*, pe 10 rulări). Autorii verifică trei explicații propuse în literatură: anizotropia (vectori adunați într-un con îngust), redundanța dimensiunilor și dimensiunile *outlier*. Apoi fac o analiză de atribuire: elimină **câte o singură dimensiune** și măsoară cum se schimbă performanța medie pe toate seturile de date.

**Rezultatele.** După eliminarea a 50% din dimensiuni, embedding-urile păstrează aproximativ 95% din performanță la clasificare și 90% la retrieval. Niciuna dintre cele trei explicații nu se corelează puternic cu acest efect. Analiza de atribuire arată însă că fiecare model are multe dimensiuni *degrading*, adică dimensiuni fără de care performanța **crește**. De exemplu, Contriever are 498 din 768 (65%) pe NanoBEIR. Aceste dimensiuni sunt răspândite uniform în vector. Explicația autorilor este că eliminarea aleatorie scoate atât dimensiuni utile, cât și dimensiuni care strică, iar efectele se compensează. Când se elimină doar dimensiunile degrading, performanța crește sau scade mult mai încet. Când se elimină doar cele utile, performanța scade rapid. Nicio dimensiune nu este degrading pe toate cele 13 seturi de date. Eliminarea aleatorie a 50% din dimensiuni este comparabilă cu reducerea prin PCA la 50%.

**Legătura cu proiectul.** Este articolul pe care îl reproducem pe date în limba română. Folosim aceeași evaluare (protocolul MTEB) pentru metoda 1 (trunchierea *last-K* / *random-K* și comparația cu PCA) și pentru metoda 2 (analiza de atribuire). Diferențele față de articol sunt:
- limba (română în loc de engleză);
- sarcinile: 3 sarcini de clasificare (MOROCO topic și dialect, LaRoSeDa), fără retrieval;
- două modele care nu sunt antrenate contrastiv: Word2Vec, care este static, și Romanian BERT, care este preantrenat doar prin *masked language modeling*.

### Kovaleva et al. (2021): *BERT Busters*

**Problema.** Studiile de *pruning* arătaseră că modelele Transformer sunt robuste la eliminarea unei mari părți din ponderi. Autorii verifică dacă există, totuși, un număr foarte mic de ponderi de care modelul depinde critic.

**Metoda.** Ei caută dimensiuni *outlier* în ultimul LayerNorm din fiecare strat: dimensiuni în care atât factorul de scalare, cât și bias-ul se abat cu cel puțin 3σ de la medie, în cel puțin jumătate din straturi. Aceste dimensiuni sunt dezactivate (puse la zero) în toate straturile. Efectul este măsurat pe pierderea de *masked language modeling* (pe WikiText) și pe GLUE, pentru mai multe modele: BERT în mai multe mărimi, mBERT, RoBERTa, BART, ELECTRA, XLNet și GPT-2.

**Rezultatele.** La BERT-base există două astfel de dimensiuni, 308 și 381, aflate pe aceleași poziții în toate straturile. Dezactivarea lor înseamnă doar 48 de ponderi, sub 0,0001% din model, dar crește pierderea MLM de la 2,30 la 4,53. După *fine-tuning*, scorul scade drastic pe GLUE (de exemplu, cu 44 de puncte pe STS-B și cu 32 pe CoLA). Dezactivarea aceluiași număr de dimensiuni oarecare nu are aproape niciun efect. Autorii sugerează că aceste outlieri sunt probabil cauza anizotropiei spațiului de reprezentare la BERT.

**Legătura cu proiectul.** Takeshita et al. adaptează definiția pentru embedding-uri: o dimensiune este outlier dacă valoarea ei în embedding-ul mediu se abate cu peste 3σ de la celelalte. La modelele lor, eliminarea outlierilor nu contează mai mult decât eliminarea altor dimensiuni. Am repetat testul pe modelele noastre:
- **Word2Vec și MiniLM:** nu au outlieri.
- **E5:** are 4 outlieri, iar eliminarea lor nu are efect, la fel ca în articolul de bază.
- **Romanian BERT:** are 7 outlieri, iar eliminarea lor crește performanța relativă la 101,8%, față de 99,9% ± 0,04 la eliminarea aceluiași număr de dimensiuni oarecare. 4 dintre cei 7 sunt degrading.

Romanian BERT este singurul model din proiect preantrenat doar prin MLM, fără antrenare contrastivă, adică exact tipul de model studiat de Kovaleva et al.

### Rudman et al. (2022): *IsoScore*

**Problema.** Mai multe studii susțin că embedding-urile contextuale (BERT, GPT-2) nu își folosesc uniform toate dimensiunile, adică nu sunt *izotrope*. Autorii arată că măsurile folosite pentru a ajunge la această concluzie sunt nepotrivite. De exemplu, similaritatea cosinus medie între perechi aleatorii depinde puternic de media datelor, iar *variance explained ratio* cere alegerea dinainte a numărului de componente principale.

**Metoda.** Autorii formulează șase proprietăți pe care ar trebui să le aibă o măsură a izotropiei: să nu depindă de media datelor, să fie invariantă la rotații, să crească liniar cu numărul de dimensiuni folosite uniform etc. Ei arată că măsurile existente nu le îndeplinesc și propun **IsoScore**. Datele sunt rotite cu PCA, vectorul de varianțe este normalizat și se măsoară cât de departe este de distribuția perfect uniformă. Scorul ia valori între 0 și 1 și aproximează **fracțiunea de dimensiuni folosite uniform**.

**Rezultatele.** Pe modelele contextuale testate (GPT, GPT-2, BERT, DistilBERT), IsoScore iese foarte mic, sub 0,18. Concluzia autorilor este că aceste modele folosesc chiar mai puține dimensiuni decât se credea. Totodată, concluziile bazate pe similaritatea cosinus medie pot fi înșelătoare.

**Legătura cu proiectul.** Dacă un model folosește uniform doar o mică parte din dimensiuni, ne-am aștepta ca restul să poată fi eliminat fără pierderi. Takeshita et al. testează exact această explicație, măsurând izotropia și cu IsoScore, și nu găsesc o legătură puternică cu robustețea la trunchiere. În proiect, anizotropia apare la Romanian BERT: similaritatea cosinus medie dintre două texte oarecare este 0,82. Cu doar 8 exemple pe clasă (protocolul MTEB), acuratețea lui la MOROCO topic scade la 57,3%, deși cu tot setul de antrenare este cel mai bun model (85,4%). Dacă dimensiunile sunt standardizate, acuratețea urcă la 67,7%, la nivelul celorlalte modele. Conform lui Rudman et al., similaritatea cosinus medie nu este o măsură de încredere a izotropiei, așa că un calcul al IsoScore pe cele 4 modele ar întări această observație.

## Darius: reducerea dimensionalității și resurse pentru română

### Kusupati et al. (2022): *Matryoshka Representation Learning*

**Problema.** Un embedding are de obicei o dimensiune fixă, deși unele sarcini ar putea folosi un vector mult mai mic. Autorii vor un singur vector care să funcționeze la mai multe dimensiuni, fără a antrena câte un model pentru fiecare.

**Metoda.** În timpul antrenării, pierderea este calculată simultan pe mai multe prefixe ale vectorului (de exemplu primele 12, 24, 48, ..., 768 de dimensiuni la BERT). Astfel, modelul învață să pună informația cea mai importantă în primele dimensiuni. Metoda este testată pe imagini și pe text.

**Rezultatele.** Prefixele sunt cel puțin la fel de bune ca modelele antrenate separat la aceeași dimensiune. Pe ImageNet, autorii obțin aceeași acuratețe cu un embedding de până la 14 ori mai mic.

**Legătura cu proiectul.** În articol, tăierea ultimelor dimensiuni merge pentru că modelul a fost antrenat special pentru asta. Modelele noastre nu sunt antrenate așa, și totuși, cu ultimele 50% din dimensiuni eliminate (*last-K*), păstrează între 94% și 100% din performanță.

### Tsukagoshi & Sasano (2025): *Redundancy, Isotropy, and Intrinsic Dimensionality of Prompt-based Text Embeddings*

**Problema.** Modelele de embedding bazate pe *prompt* produc vectori cu mii de dimensiuni, costisitori de stocat și de folosit. Autorii studiază cât pot fi reduși acești vectori fără reantrenare și dacă toate sarcinile tolerează la fel reducerea.

**Metoda.** Ei păstrează doar primele dimensiuni ale vectorului și evaluează pe sarcini din MTEB, în engleză: clasificare, clustering, retrieval și similaritate semantică. Compară și cu alte metode, printre care dimensiuni alese aleatoriu și PCA. Pentru a explica rezultatele, măsoară dimensionalitatea intrinsecă și izotropia embedding-urilor.

**Rezultatele.** Cu primele 25% din dimensiuni, performanța scade foarte puțin. Clasificarea și clusteringul rezistă cel mai bine, iar retrieval și similaritatea semantică scad mai repede. Embedding-urile pentru primele două au dimensionalitate intrinsecă și izotropie mai mici, ceea ce sugerează că sunt mai redundante.

**Legătura cu proiectul.** Este articolul cel mai apropiat de metoda 1: trunchiere, comparată cu eliminarea aleatorie și cu PCA. Vedem un efect asemănător pe română: cu primele 30% din dimensiuni, MiniLM, Romanian BERT și E5 păstrează cel puțin 95% din performanță pe toate cele trei sarcini. Word2Vec este mai sensibil și scade până la 86% la MOROCO topic.

### Dumitrescu et al. (2021): *LiRo*

**Problema.** Pentru engleză există benchmark-uri standard precum GLUE, dar resursele pentru română erau împrăștiate, iar modelele erau greu de comparat între ele.

**Metoda.** Autorii construiesc un benchmark open-source cu leaderboard public, care cuprinde 10 sarcini, printre care clasificare după topic, analiza sentimentului, NER, traducere și similaritate semantică. Pe lângă seturile de date existente, adaugă trei noi: RO-STS, XQuAD-ro și Wiki-ro.

**Rezultatele.** LiRo oferă metrici și scoruri de referință pentru fiecare sarcină, de exemplu 88,03 Macro-F1 la MOROCO topic. La similaritate semantică (RO-STS), Romanian BERT obține rezultate mai bune decât mBERT.

**Legătura cu proiectul.** Ambele seturi de date ale noastre, MOROCO și LaRoSeDa, fac parte din LiRo, iar Romanian BERT este printre modelele folosite de autori. LiRo compară modele după performanță, dar nu studiază de câte dimensiuni au nevoie embedding-urile. Aceasta este întrebarea pe care o punem noi.
