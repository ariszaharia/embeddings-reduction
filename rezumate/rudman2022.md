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

**În proiectul nostru** nu am calculat IsoScore. Robustețea la trunchiere o măsurăm direct, în `eval_trunchiere.ipynb`, iar rolul fiecărei dimensiuni prin analiza de atribuire, în `eval_atribuire.ipynb` (vezi [Takeshita et al.](takeshita2025.md)).
