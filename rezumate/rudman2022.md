# Rudman et al. (2022): *IsoScore*

*IsoScore: Measuring the Uniformity of Embedding Space Utilization*, Findings of ACL 2022
https://aclanthology.org/2022.findings-acl.262/

## Pe scurt

Măsurile folosite înainte pentru izotropie (cât de uniform își folosește un model dimensiunile) sunt greșite. Autorii propun **IsoScore**, un scor între 0 și 1 care aproximează **ce fracțiune din dimensiuni este folosită uniform**.

## Problema

Mai multe studii spuneau că embedding-urile contextuale (BERT, GPT-2) sunt **anizotrope**: vectorii nu se întind uniform pe toate dimensiunile, ci stau adunați într-o zonă mică. Autorii arată că măsurile folosite pentru această concluzie au probleme:
- **Similaritatea cosinus medie** între perechi aleatorii depinde puternic de media datelor. Dacă muți tot norul de puncte, scorul se schimbă, deși forma norului rămâne aceeași.
- **Variance explained ratio** cere să alegi dinainte câte componente principale te interesează.
- Alte măsuri nu sunt invariante la rotații sau nu cresc atunci când crește numărul de dimensiuni folosite.

## Metoda

Autorii formulează 6 proprietăți pe care ar trebui să le aibă o măsură bună a izotropiei. De exemplu, ea ar trebui:
- să nu depindă de media datelor;
- să fie invariantă la rotații și la scalare;
- să crească liniar cu numărul de dimensiuni folosite uniform.

Ei arată că măsurile vechi nu respectă aceste proprietăți și propun **IsoScore**:
1. Centrează datele și le rotesc cu PCA, astfel încât dimensiunile să devină necorelate.
2. Iau vectorul de varianțe pe fiecare componentă și îl normalizează.
3. Măsoară cât de departe este acest vector de cel uniform, în care toate varianțele sunt egale.
4. Transformă distanța într-un scor între 0 și 1:
   - **1:** toate dimensiunile sunt folosite la fel, deci spațiul este perfect izotrop;
   - **≈ 0:** o singură direcție contează;
   - **≈ k/n:** sunt folosite uniform k din n dimensiuni.

## Rezultatele

- Pe modelele contextuale testate (GPT, GPT-2, BERT, DistilBERT), IsoScore iese **foarte mic**, deci aceste modele folosesc uniform doar o mică parte din dimensiuni, chiar mai puțin decât se credea.
- Concluziile bazate pe similaritatea cosinus medie pot fi înșelătoare.

## Legătura cu proiectul

**De ce contează pentru paperul de bază.** Dacă un model folosește uniform doar o mică parte din dimensiuni, ne-am aștepta ca restul să poată fi scos fără pierderi. Takeshita et al. testează exact această explicație cu IsoScore (§3.1) și nu găsesc o corelație puternică cu robustețea la trunchiere: Pearson −0,47.

**Ce am făcut noi** în `eval_spatiu.ipynb`:
- am implementat IsoScore după algoritmul din paper și l-am verificat:

  | Date de test | IsoScore obținut | Valoare așteptată |
  |---|---|---|
  | Date izotrope | 0,997 | ≈ 1 |
  | O singură direcție | 0,000 | ≈ 0 |
  | Jumătate din dimensiuni | 0,489 | ≈ 0,5 |

- l-am calculat pe 10K texte de train, pentru fiecare model și set de date;
- l-am comparat cu performanța relativă la trunchierea last-50% din rezultatele lui Darius.

| Model | IsoScore | Performanță relativă la last-50% |
|---|---|---|
| Word2Vec | 0,169 | 96,0% |
| MiniLM | 0,104 | 98,7% |
| E5 | 0,085 | 99,2% |
| RoBERT | **0,029** | 99,0% |

**Concluzii:**
- **Toate modelele au IsoScore mic,** deci folosesc uniform doar 3–17% din dimensiuni, în acord cu Rudman et al.
- **Corelația cu robustețea:** pe toate cele 4 modele, Pearson este −0,45, foarte apropiat de valoarea din paper (−0,47). Fără Word2Vec, corelația scade la −0,20. Concluzia paperului se confirmă: izotropia nu explică de ce trunchierea merge.
- **RoBERT este cel mai anizotrop model:**
  - IsoScore 0,029;
  - similaritatea cosinus medie dintre două texte oarecare este 0,82.
- **Explicația unei anomalii.** Cu doar 8 exemple pe clasă (protocolul MTEB), RoBERT ia doar 57,3% la MOROCO topic, deși cu tot setul de train este cel mai bun model (85,4%). Dacă dimensiunile sunt standardizate, urcă la 67,7%. Anizotropia face ca regresia logistică fără scalare să aibă nevoie de multe exemple.
