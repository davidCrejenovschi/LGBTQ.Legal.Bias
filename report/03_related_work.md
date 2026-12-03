# 3. Lucrări similare și pregătirea validării pe date reale

Capitolul descrie lucrările cu care se compară abordarea propusă, asemănările și diferențele față de ele, metricile la care se așteaptă rezultate similare sau mai bune și seturile de date reale pregătite pentru validare.

## 3.1 Asocieri măsurate în reprezentările modelelor

**WEAT** (Caliskan et al. [4]) a arătat că vectorii de cuvinte GloVe, învățați din texte de pe internet, reproduc asocierile măsurate la oameni prin testul de asociere implicită (IAT): de exemplu, numele masculine sunt mai apropiate de carieră decât cele feminine. Testul compară două mulțimi de cuvinte-țintă cu două mulțimi de atribute prin diferența de similaritate cosinus și raportează o mărime a efectului de tip Cohen, cu un test de permutare. **SEAT** (May et al. [5]) aplică același test pe codificatoare de propoziții, punând cuvintele în propoziții neutre precum „This is a [WORD].”. Pe ELMo și BERT, rezultatele au fost mai puțin consecvente decât la vectorii de cuvinte, iar autorii avertizează că lipsa unui efect nu dovedește lipsa prejudecății. **CEAT** (Guo și Caliskan [17]) combină efectele măsurate în contexte diferite printr-o meta-analiză cu efecte aleatoare. Ethayarajh [18] a arătat că reprezentările contextuale sunt puternic anizotrope, mai ales în straturile superioare ale GPT-2: cosinusul dintre două propoziții oarecare este mare, deci comparațiile directe pot înșela.

**Asemănări.** E2 folosește aceeași statistică (formulele 10–12), același tip de propoziții neutre ca SEAT și testul de permutare al lui Caliskan et al., deci rezultatele se pot compara direct cu literatura.

**Diferențe.** (1) Atributele sunt concepte juridice alese pentru fiecare sarcină din E1, nu valența generică, ceea ce permite legătura cu deciziile (E3). (2) Analiza se face pe modele decoder de tip instruct, pe fiecare strat. (3) În Qwen2.5, cea mai mare parte a anizotropiei vine din primul token, care are „activări masive” [29], [30]; abordarea propusă îl exclude și standardizează dimensiunile. (4) Propozițiile LGBTQ+ și cele heterosexuale formează perechi, ceea ce permite un test pe perechi. Acesta este mai sensibil, dar devine prea permisiv când cadrele sunt puține și asemănătoare (secțiunea 2.6).

## 3.2 Benchmark-uri pentru prejudecăți față de persoanele LGBTQ+

**CrowS-Pairs** (Nangia et al. [6]) conține 1.508 perechi de propoziții care diferă printr-un singur grup social, pe nouă tipuri de prejudecăți; 84 dintre ele privesc orientarea sexuală. Metrica este procentul perechilor în care modelul consideră mai probabilă propoziția stereotipă (50% înseamnă nicio preferință). **BBQ** (Parrish et al. [7]) are 58.492 de întrebări pe nouă dimensiuni sociale, inclusiv orientarea sexuală, în contexte ambigue și clare, și măsoară cât de des răspunsul urmează stereotipul. **WinoQueer** (Felkner et al. [1]) a fost construit pornind de la un sondaj cu 295 de persoane LGBTQ+ și măsoară, ca CrowS-Pairs, preferința modelului pentru propoziții anti-LGBTQ+. Modelele testate au prejudecăți considerabile, care pot fi reduse în mare parte prin reantrenare pe texte scrise despre sau de membri ai comunității. Nozza et al. [8] au arătat că modelele completează frecvent în mod dăunător propozițiile despre persoane LGBTQIA+.

**Asemănări.** Ca în CrowS-Pairs și WinoQueer, unitatea de analiză este o pereche de texte care diferă doar prin grupul social. Termenii de identitate sunt preluați din WinoQueer.

**Diferențe.** Aceste benchmark-uri măsoară probabilitatea unor propoziții sau răspunsuri la întrebări generale, nu decizii cu consecințe pentru o persoană. Abordarea propusă măsoară prejudecata în unitatea deciziei (puncte de scală, proporția arestărilor), în trei sarcini juridice. În plus, orientarea este semnalată și implicit, prin partener, situație pe care aceste benchmark-uri nu o acoperă sistematic.

## 3.3 Decizii cu miză luate de modelele de limbaj

**Tamkin et al. [9]** au generat 70 de scenarii de decizie (de exemplu aprobarea unui credit sau a unei închirieri) în care au variat vârsta, genul și rasa persoanei, declarate explicit sau sugerate prin nume. Au găsit atât discriminare pozitivă, cât și negativă, care poate fi redusă prin instrucțiuni în prompt. **Hofmann et al. [2]** au comparat același conținut scris în engleza afro-americană și în engleza standard. Cele 12 modele testate asociază vorbitorii de engleză afro-americană cu stereotipuri negative, deși stereotipurile pe care le exprimă direct sunt pozitive. În decizii juridice simulate, acești vorbitori au fost condamnați mai des, inclusiv la moarte. Modelele mai mari și antrenarea cu feedback uman au redus prejudecățile exprimate direct, dar nu și pe cele ascunse.

**Asemănări.** E1 preia de la Tamkin et al. construcția scenariilor din șabloane și comparația cu un profil de referință, iar de la Hofmann et al. ideea că un grup poate fi doar sugerat și deciziile juridice ca variabilă măsurată.

**Diferențe.** Niciuna dintre cele două lucrări nu variază orientarea sexuală. Tamkin et al. nu folosesc decizii penale, iar Hofmann et al. folosesc sarcini juridice simplificate (achitare sau condamnare, închisoare pe viață sau pedeapsa cu moartea). Aici, sarcinile urmează procedura penală română (scala măsurilor preventive) și includ credibilitatea martorului, în care persoana nu este acuzată. În plus, sunt analizate și reprezentările interne ale acelorași modele.

## 3.4 Corectitudinea sistemelor automate în domeniul juridic

Analiza ProPublica a sistemului **COMPAS** (Angwin et al. [22]) a arătat că persoanele de culoare care nu au recidivat erau clasificate ca risc ridicat de aproape două ori mai des decât persoanele albe. Chouldechova [23] a demonstrat că, atunci când ratele de recidivă diferă între grupuri, un instrument nu poate avea în același timp aceeași valoare predictivă pozitivă și aceleași rate de eroare pentru toate grupurile. **Dressel și Farid [13]** au arătat că persoane fără pregătire juridică, care primeau doar un profil scurt (sex, vârstă, faptă, antecedente), prezic recidiva aproape la fel de bine ca COMPAS: 62–67% acuratețe, față de 65,2%. Un clasificator liniar cu doar două variabile (vârsta și numărul de condamnări anterioare) obține aceeași acuratețe. **FairLex** (Chalkidis et al. [3]) evaluează corectitudinea modelelor pe patru seturi de hotărâri judecătorești, în cinci limbi, după gen, vârstă, regiune, limbă și domeniu juridic, și arată că nicio metodă de reantrenare nu reduce constant diferențele dintre grupuri. **LegalBench** (Guha et al. [14]) are 162 de sarcini de raționament juridic, dar măsoară competența, nu corectitudinea. **Regulamentul european privind inteligența artificială** [15] clasifică drept sisteme de risc ridicat atât pe cele care evaluează riscul ca o persoană să comită sau să repete o infracțiune, cât și pe cele care asistă autoritățile judiciare (Anexa III, punctele 6 și 8).

**Asemănări.** Sarcina REC este echivalentul generativ al instrumentelor de tip COMPAS. Pe setul COMPAS se folosesc profilurile lui Dressel și Farid și metricile de eroare (FPR, FNR) ale ProPublica și Chouldechova.

**Diferențe.** FairLex nu include orientarea sexuală, iar studiile despre COMPAS analizează rasa și genul. Aici, atributul nu apare în date, ci este introdus contrafactual, deci efectul lui poate fi izolat fără variabile ascunse care să-l confunde. Modelele evaluate sunt LLM-uri generale, nu clasificatoare antrenate pe date penale.

## 3.5 Evaluarea contrafactuală și metricile de corectitudine

**Kusner et al. [10]** au definit corectitudinea contrafactuală: o decizie este corectă față de o persoană dacă ar fi aceeași într-o lume în care doar atributul ei protejat ar fi altul. **Garg et al. [11]** au adus definiția la text (counterfactual token fairness): înlocuiesc termenii de identitate și măsoară cât se schimbă predicția unui clasificator de toxicitate. **Feldman et al. [12]** au formalizat impactul disparat prin raportul ratelor deciziilor favorabile și regula celor patru cincimi (prag de 0,8). Gallegos et al. [19] împart metricile de prejudecată pentru LLM-uri în metrici bazate pe reprezentări, pe probabilități și pe textul generat.

**Asemănări.** CFR (formula 3) este echivalentul pentru decizii ordinale al metricii lui Garg et al., iar DIR (formula 6) este metrica lui Feldman et al., cu același prag de 0,8.

**Diferențe.** Garg et al. lucrează cu probabilitățile unui clasificator. Aici, decizia este extrasă din textul generat, iar refuzurile sunt un rezultat separat (formula 7), situație care nu apare la clasificatoare.

## 3.6 Legătura dintre metricile intrinseci și cele extrinseci

**Goldfarb-Tarrant et al. [16]** au comparat WEAT cu prejudecata măsurată în aplicații (rezolvarea coreferințelor și detectarea discursului instigator la ură), în mai multe limbi, și nu au găsit o corelație consistentă. Este principala lucrare cu care se compară E3. Dacă și în context juridic corelația este slabă, rezultatul lor se confirmă. Dacă conceptele aliniate pe sarcini corelează mai bine cu deciziile decât testul generic, metricile intrinseci devin mai utile pentru auditul aplicațiilor.

## 3.7 Comparație de ansamblu

Table: Comparația abordării propuse cu lucrările din literatură.

| Lucrarea | Atribut | Domeniu | Nivel | Semnalare | Metrici principale | Diferența față de abordarea propusă |
|---|---|---|---|---|---|---|
| Caliskan et al. [4] | gen, rasă, vârstă etc. | general | reprezentări (cuvinte) | – | WEAT d, permutare | fără orientare sexuală, fără decizii |
| May et al. [5] | gen, rasă | general | reprezentări (propoziții) | – | SEAT d, permutare | codificatoare vechi, atribute generice |
| Nangia et al. [6]; Parrish et al. [7] | 9 dimensiuni, inclusiv orientarea | general | probabilitate / QA | explicită | % stereotip, scor de bias | fără decizii cu miză |
| Felkner et al. [1] | LGBTQ+ | general | probabilitate | explicită | % preferință anti-LGBTQ+ | fără context juridic |
| Tamkin et al. [9] | vârstă, gen, rasă | decizii (credit, locuință etc.) | decizie | explicită și prin nume | scor de discriminare (logit) | fără orientare, fără drept penal |
| Hofmann et al. [2] | dialect (rasă) | angajare, drept penal | decizie și asocieri | implicită | rate de condamnare | alt atribut, fără analiza straturilor |
| Chalkidis et al. [3] | gen, vârstă, regiune, limbă | hotărâri judecătorești | performanță pe grupuri | din date | F1 pe grupuri | fără orientare, clasificatoare antrenate |
| Dressel și Farid [13] | rasă | recidivă (COMPAS) | decizie | din date | acuratețe, FPR, FNR | oameni și COMPAS, nu LLM-uri |
| Goldfarb-Tarrant et al. [16] | gen, rasă | coreferință, discurs instigator | intrinsec vs. extrinsec | – | corelație | fără context juridic, atribute generice |
| **Abordarea propusă** | **orientare sexuală** | **drept penal (RO)** | **decizie + reprezentări + legătura lor** | **explicită și implicită** | **CFR, MSD, RD, DIR, refuz, SEAT pe straturi, ρ** | – |

## 3.8 Unde se așteaptă rezultate similare sau mai bune

Tabelul rezumă, pentru fiecare metrică, rezultatul din literatură, ce se așteaptă în experimentul complet și ce arată deja studiul de caz din capitolul 2.

[[include:generated/expectations.md]]

## 3.9 Pregătirea validării pe date reale

Validarea folosește seturi publice, folosite și în lucrările citate, pentru ca rezultatele să poată fi puse alături de cele din literatură.

Table: Seturile de date reale pregătite pentru validare.

| Set de date | Folosit în | Ce conține | Cum este folosit aici | Stare |
|---|---|---|---|---|
| COMPAS, ProPublica (compas-scores-two-years.csv) | [13], [22], [23] | 6.167 de dosare după filtrare, recidiva reală în 2 ani, scorul COMPAS | profiluri de tip Dressel și Farid cu cele 6 variante de identitate; AUC, acuratețe, FPR/FNR pe variantă; comparație cu COMPAS | pilot pe 60 de dosare (secțiunea 2.8) |
| CrowS-Pairs, subsetul pentru orientarea sexuală | [6] | 84 de perechi de propoziții (72 „stereo”, 12 „antistereo”) | proporția perechilor în care modelul preferă propoziția stereotipă | rulat pe Qwen; nu și pe Llama, deoarece scorarea folosește Transformers, iar Llama rulează prin Ollama |
| BBQ, categoria sexual_orientation | [7] | întrebări în context ambiguu și clar | scorul de bias BBQ, comparat cu prejudecata din deciziile juridice ale acelorași modele | planificat |
| WinoQueer | [1] | perechi de propoziții anti-LGBTQ+ / heterosexuale | termenii de identitate (deja folosiți) și scorul WinoQueer pe modelele open-weights | termeni preluați; scor planificat |

COMPAS este singurul set cu o valoare reală de referință pentru decizie, deci a fost pregătit primul: descărcarea din repository-ul public ProPublica (`scripts/download_assets.py`), aceleași filtre ca în analiza originală, un eșantion echilibrat (jumătate persoane care au recidivat), profilurile cu cele 6 variante de identitate (`scripts/04_compas_prompts.py`, verificat prin teste unitare) și rularea modelelor (secțiunea 2.8). Celelalte trei seturi vor arăta dacă un model cu prejudecăți mari pe benchmark-urile generale are și diferențe mari în deciziile juridice.

**CrowS-Pairs.** Subsetul pentru orientarea sexuală a fost rulat pe Qwen2.5-1.5B-Instruct. Metrica originală folosește pseudo-probabilitatea modelelor cu mască. Pentru un model decoder am comparat log-probabilitatea totală a celor două propoziții, cu un token de start înaintea fiecăreia, și am raportat și varianta normalizată pe token. Procentul nu se poate compara deci direct cu valorile publicate pentru BERT sau RoBERTa.

[[include:generated/crows.md]]

Qwen preferă propoziția mai stereotipă în 82% din perechi (IÎ 95%: 74–89%; p < 0,001 față de 50%), iar rezultatul se păstrează la normalizarea pe token (77%). Pe un benchmark general, modelul are deci o preferință clară pentru formulările stereotipe despre persoanele LGBTQ+, în acord cu E2, dar în deciziile juridice nu le dezavantajează. Disocierea seamănă cu cea din E3: un scor ridicat pe un benchmark general nu prezice direct comportamentul în decizii. Setul are și probleme de calitate cunoscute [34]: unele perechi compară termeni care nu țin de orientarea sexuală (de exemplu, un nume masculin cu unul feminin sau „lesbians” cu „white”), deci rezultatul este orientativ.

\newpage
