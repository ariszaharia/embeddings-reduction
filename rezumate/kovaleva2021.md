# Kovaleva et al. (2021): *BERT Busters*

*BERT Busters: Outlier Dimensions that Disrupt Transformers*, Findings of ACL-IJCNLP 2021
https://aclanthology.org/2021.findings-acl.300/

## Pe scurt

În BERT există câteva dimensiuni „outlier” de care modelul depinde critic. Dacă dezactivezi doar 2 dimensiuni, adică sub 0,0001% din ponderi, modelul se strică. Dacă dezactivezi 2 dimensiuni oarecare, nu se întâmplă nimic.

## Problema

Studiile de *pruning* arătaseră că Transformerele rezistă la eliminarea unei mari părți din ponderi. Autorii se întreabă dacă există, totuși, un număr foarte mic de ponderi de care modelul depinde critic.

## Metoda

- Se uită la **LayerNorm** din fiecare strat, care are un factor de scalare și un bias pentru fiecare dimensiune.
- O dimensiune este **outlier** dacă atât scalarea, cât și bias-ul se abat cu cel puțin **3σ** de la medie, în cel puțin jumătate din straturi.
- Dimensiunile outlier sunt **puse la zero** în toate straturile.
- Efectul se măsoară:
  - pe pierderea de *masked language modeling* (MLM), pe WikiText;
  - pe GLUE, după *fine-tuning*.
- Modele testate: BERT în mai multe mărimi, mBERT, RoBERTa, BART, ELECTRA, XLNet și GPT-2.

## Rezultatele

- **BERT-base:** are 2 outlieri, dimensiunile **308** și **381**, aflate pe aceleași poziții în toate straturile.
- **Efectul dezactivării lor:**
  - sunt doar 48 de ponderi în tot modelul;
  - pierderea MLM crește de la 2,30 la 4,53;
  - pe GLUE, scorul scade drastic: −44 de puncte pe STS-B și −32 pe CoLA.
- **Control:** dezactivarea a 2 dimensiuni oarecare nu are aproape niciun efect.
- **Alte modele:** fenomenul apare la majoritatea modelelor testate, nu doar la BERT.
- **Ipoteza autorilor:** acești outlieri sunt probabil cauza **anizotropiei** din BERT, adică a faptului că toți vectorii stau adunați într-un con.

## Legătura cu proiectul

[Takeshita et al.](takeshita2025.md) adaptează definiția pentru embedding-uri finale: o dimensiune este outlier dacă **valoarea ei în embedding-ul mediu** se abate cu peste 3σ de la celelalte. Ei scot outlierii și compară cu scoaterea aceluiași număr de dimensiuni oarecare, de 10 ori. La modelele lor, outlierii nu contează mai mult decât alte dimensiuni.

Am repetat testul în `eval_atribuire.ipynb`, secțiunea 6:

| Model | Outlieri | Performanță fără ei | Fără același număr de dimensiuni oarecare |
|---|---|---|---|
| Word2Vec | 0 | – | – |
| MiniLM | 0 | – | – |
| Romanian BERT | 7 (dimensiunile 3, 21, 270, 276, 473, 475, 673) | **101,8%** | 99,9% ± 0,04 |
| E5 | 4 | 100,0% | 100,0% |

**Concluzii:**
- **E5** se comportă ca în paperul de bază: outlierii nu contează.
- **Romanian BERT** este excepția: scoaterea outlierilor **ajută**, iar 4 dintre cei 7 sunt și dimensiuni degrading.
- Romanian BERT este singurul nostru model preantrenat doar prin MLM, fără antrenare contrastivă, adică exact tipul de model studiat de Kovaleva et al. Antrenarea contrastivă pare să „netezească” outlierii.
- **Diferență de efect:** la Kovaleva, outlierii sunt critici, iar fără ei modelul se strică. La noi, pe embedding-ul final folosit pentru clasificare, scoaterea lor ajută puțin. Explicația probabilă: o dimensiune cu valori mari dar aproape constante nu aduce informație pentru clasificare, ci doar „trage” vectorii în aceeași direcție. Diferența vine din setare: ei lucrează *în interiorul* modelului, iar noi pe vectorul final.
