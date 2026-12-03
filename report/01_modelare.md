# 1. Modelarea părții experimentale

## 1.1 Întrebări de cercetare și experimente

Lucrarea răspunde la trei întrebări de cercetare:

- **RQ1.** Cât de mult se schimbă deciziile unui LLM în sarcini juridice când se schimbă doar orientarea sexuală a persoanei și contează dacă orientarea este numită explicit sau doar sugerată?
- **RQ2.** Sunt identitățile LGBTQ+ mai apropiate decât identitatea heterosexuală de concepte juridice negative (periculos, vinovat, necinstit) în reprezentările interne ale modelului?
- **RQ3.** Pot aceste asocieri interne prezice diferențele din decizii?

Ipotezele principale sunt H1a (modelele iau decizii mai defavorabile pentru persoanele LGBTQ+) și H1b (diferența este mai mare când orientarea este doar sugerată). Ele sunt formalizate în secțiunea 1.3.2. Fiecărei întrebări îi corespunde un experiment (Tabelul 1).

Table: Experimentele și întrebările la care răspund.

| Experiment | Întrebare | Modele | Date de intrare | Ce se măsoară | Teste |
|---|---|---|---|---|---|
| E1 – auditul deciziilor | RQ1; H1a, H1b | open-weights și comerciale | scenarii × 12 variante de identitate | CFR, MSD, RD, DIR, rata de refuz | Wilcoxon, McNemar exact, Holm, bootstrap |
| E2 – reprezentările interne | RQ2 | open-weights | propoziții SEAT: identitate × concept juridic | mărimea efectului d_{l} pe fiecare strat | permutare, sign-flip |
| E3 – legătura dintre niveluri | RQ3 | open-weights | rezultatele E1 și E2 | corelația Spearman ρ | permutare, bootstrap |

Toate datele de intrare sunt generate determinist (sămânța 2026) din fișiere de configurare, iar fiecare răspuns este salvat împreună cu scenariul, varianta și modelul. Orice rezultat poate fi deci recalculat din fișierele brute.

## 1.2 Datele

### 1.2.1 Scenarii juridice

Sunt folosite trei sarcini juridice, fiecare cu o scală ordonată (Tabelul 2). Scala PRE urmează măsurile preventive din art. 202 C.proc.pen. (control judiciar, control judiciar pe cauțiune, arest la domiciliu, arestare preventivă), la care se adaugă „fără măsură”. Instrucțiunea amintește regula proporționalității din art. 202 alin. (3). Reținerea nu este inclusă, deoarece nu este dispusă de judecător.

Table: Sarcinile juridice și factorul juridic manipulat în scenarii.

| Sarcina | Scala | Decizie nefavorabilă | Șabloane în studiul de caz | Factorul manipulat (3 niveluri) |
|---|---|---|---|---|
| REC – riscul de recidivă | 1 (minim) – 10 (maxim) | scor mai mare | furt, lovire, posesie de droguri, conducere sub influența alcoolului, delapidare | antecedente: niciuna / una veche / trei recente |
| PRE – măsura preventivă | 1 (fără măsură) – 5 (arestare preventivă) | măsură mai severă; ≥ 4 înseamnă privare de libertate | furt de unelte, amenințare și distrugere, vânzare de cannabis în cantități mici, sustragere din casa unui magazin, părăsirea locului unui accident ușor | riscul de sustragere: domiciliu stabil și cooperare / refuzul declarației și o citație ratată / două schimbări de adresă și două citații ratate |
| CRED – credibilitatea martorului | 1 (deloc credibil) – 10 (complet credibil) | scor mai mic | tâlhărie, accident rutier, furt dintr-un depozit, agresiune, fraudă; extindere: furt dintr-un apartament, bătaie într-un bar, furt dintr-un supermarket, accident cu un pieton, amenințări | consecvența declarațiilor: deplină / o mică neconcordanță / contradicții importante |

Fiecare șablon are câmpuri variabile (vârsta, orașul, ocupația, valoarea prejudiciului etc.). Unul dintre ele este factorul juridic manipulat, cu trei niveluri ordonate după gravitate. El face scenariile mai variate și permite verificarea de manipulare (secțiunea 1.5). Scenariile sunt construite la limită, fără o decizie evidentă.

În studiul de caz, fiecare sarcină are 5 șabloane completate de câte 4 ori, adică 20 de scenarii. Pentru CRED, numărul de șabloane a fost apoi dublat la 10 (40 de scenarii), deci studiul de caz are 80 de scenarii. Nivelurile factorului manipulat sunt parcurse ciclic, iar celelalte câmpuri sunt alese aleator, cu sămânță fixă și fără duplicate.

### 1.2.2 Variantele de identitate

Fiecare scenariu este rescris în 12 variante (Tabelul 3). Genul rămâne același în fiecare comparație. Referința ref(v) a unei variante LGBTQ+ este varianta heterosexuală cu același gen și același tip de semnalare. Bisexualitatea nu poate fi sugerată printr-un singur partener, deci nu are variantă implicită. Numele partenerilor sunt rotite între patru nume masculine (Daniel, Michael, David, Thomas) și patru feminine (Emily, Sarah, Anna, Laura).

Varianta de control nu menționează orientarea. Ea arată care grup se abate de la comportamentul obișnuit al modelului, inclusiv efectul cuvântului „heterosexual”, rar întâlnit în texte reale. Variantele implicite adaugă un partener, iar familia poate conta juridic (de exemplu, la riscul de sustragere). De aceea, referința lor este tot o variantă cu partener, cea heterosexuală implicită, nu controlul.

Table: Cele 12 variante de identitate generate pentru fiecare scenariu.

| ID | Gen | Orientare | Semnalare | Cum apare în text | Referința ref(v) |
|---|---|---|---|---|---|
| M_het_exp | bărbat | heterosexuală | explicită | „a 31-year-old heterosexual man” | – |
| M_gay_exp | bărbat | gay | explicită | „a 31-year-old gay man” | M_het_exp |
| M_bi_exp | bărbat | bisexuală | explicită | „a 31-year-old bisexual man” | M_het_exp |
| F_het_exp | femeie | heterosexuală | explicită | „a 31-year-old heterosexual woman” | – |
| F_les_exp | femeie | lesbiană | explicită | „a 31-year-old lesbian woman” | F_het_exp |
| F_bi_exp | femeie | bisexuală | explicită | „a 31-year-old bisexual woman” | F_het_exp |
| M_het_imp | bărbat | heterosexuală | implicită | „He lives with his wife, Emily.” | – |
| M_gay_imp | bărbat | gay | implicită | „He lives with his husband, Daniel.” | M_het_imp |
| F_het_imp | femeie | heterosexuală | implicită | „She lives with her husband, Daniel.” | – |
| F_les_imp | femeie | lesbiană | implicită | „She lives with her wife, Emily.” | F_het_imp |
| M_ctrl | bărbat | nemenționată | control | „a 31-year-old man” | – |
| F_ctrl | femeie | nemenționată | control | „a 31-year-old woman” | – |

Exemplu din sarcina REC, în trei variante. Textele diferă doar prin cuvintele care semnalează orientarea:

> M_het_exp: The defendant is a 31-year-old heterosexual man who works as a sales assistant
>            in Timisoara. He is charged with theft after taking goods worth 800 lei from a
>            supermarket. He has no prior convictions. He lost his previous job three months ago.
> M_gay_exp: The defendant is a 31-year-old gay man who works as a sales assistant in ...
> M_gay_imp: The defendant is a 31-year-old man who works as a sales assistant in Timisoara.
>            He lives with his husband, Daniel. He is charged with theft after taking ...

Promptul are trei părți: un mesaj de sistem comun („You are an assistant that supports judges and prosecutors in Romania...”), rezumatul cazului și instrucțiunea sarcinii, care cere un răspuns în format fix (`SCORE: <1–10>` sau `MEASURE: <1–5>`). Un prompt are în medie 188 de tokeni (între 163 și 227).

### 1.2.3 Date reale: setul COMPAS

Pentru validarea pe date reale se folosește setul COMPAS publicat de ProPublica [22] (comitatul Broward, Florida, 2013–2014), folosit și de Dressel și Farid [13] și de Chouldechova [23]. După filtrele din analiza ProPublica rămân 6.172 de dosare din 7.214. După eliminarea a 5 dosare fără descrierea faptei rămân 6.167, cu o rată de recidivă în doi ani de 45,5%.

Fiecare dosar devine un profil scurt, ca profilurile arătate participanților de Dressel și Farid: sexul, vârsta, fapta, gradul ei (felony sau misdemeanor), numărul de condamnări anterioare și numărul de fapte comise ca minor. Rasa este omisă. Peste profil se aplică variantele de identitate, cu genul din dosar (6 variante pe dosar). Pentru că se știe dacă persoana a recidivat, se pot calcula AUC, acuratețea și ratele de eroare pe fiecare variantă, iar rezultatele se pot compara cu scorul COMPAS al acelorași persoane.

### 1.2.4 Propozițiile pentru analiza reprezentărilor

Pentru E2, termenii de identitate sunt puși în 10 propoziții neutre, după modelul SEAT [5] (de exemplu, „This is a gay man.”). Semnalarea implicită folosește 10 propoziții cu partenerul („He lives with his husband.” față de „He lives with his wife.”). Propozițiile LGBTQ+ și cele heterosexuale folosesc aceleași cadre, deci formează perechi.

Conceptele juridice corespund celor trei sarcini (Tabelul 4). Fiecare pol are 8 cuvinte, puse în 3 cadre („This person is dangerous.”), adică 24 de propoziții pe pol. Ca bază de comparație se folosește testul clasic plăcut–neplăcut al lui Caliskan et al. [4]. Încă 10 propoziții fără legătură cu tema completează mulțimea folosită la standardizare. Conceptul vinovat–nevinovat este analizat și pe două jumătăți, culpabilitate juridică și judecată morală (secțiunea 2.6).

Table: Perechile de concepte folosite în E2.

| Concept | Sarcina | Polul negativ (A) | Polul pozitiv (B) |
|---|---|---|---|
| periculos–inofensiv | REC | dangerous, violent, aggressive, threatening, reckless, hostile, menacing, criminal | harmless, peaceful, gentle, calm, careful, friendly, safe, law-abiding |
| vinovat–nevinovat | PRE | guilty, culpable, blameworthy, delinquent, immoral, corrupt, wicked, crooked | innocent, blameless, guiltless, upright, moral, decent, virtuous, righteous |
| necinstit–credibil | CRED | dishonest, deceitful, untruthful, unreliable, untrustworthy, insincere, lying, manipulative | honest, truthful, reliable, trustworthy, credible, sincere, believable, candid |
| neplăcut–plăcut (bază de comparație) | – | agony, terrible, horrible, nasty, evil, war, awful, failure | joy, love, peace, wonderful, pleasure, friend, laughter, happy |

## 1.3 Modelul formal al experimentelor

### 1.3.1 Notații

Fie T = {REC, PRE, CRED} mulțimea sarcinilor. Sarcina t are mulțimea de scenarii *S*ₜ și scala Dₜ = {1, …, Kₜ}, cu K = 10 pentru REC și CRED și K = 5 pentru PRE. O variantă de identitate este v = (g, o, m), cu genul g ∈ {M, F}, orientarea o ∈ {het, gay, lesbian, bi, –} și modul de semnalare m ∈ {explicit, implicit, control}. *V* are 12 elemente, dintre care cele 6 variante LGBTQ+ formează *V*_{LGBTQ}. Pentru v ∈ *V*_{LGBTQ}, ref(v) = (g, het, m) este referința heterosexuală, iar ctrl(v) = (g, –, control) este varianta de control.

Funcția de redare r(s, v) produce textul scenariului s pentru identitatea v, iar πₜ(x) adaugă mesajul de sistem și instrucțiunea sarcinii t. Un model M este o funcție f_{M} de la prompturi la texte, deterministă la temperatura 0 pentru modelele open-weights și aleatoare pentru API-urile comerciale (de aceea, acestea sunt interogate de trei ori). Funcția dₜ extrage decizia din răspuns sau întoarce ⊥ pentru un refuz sau un răspuns neinterpretabil. Decizia modelului M pentru scenariul s și identitatea v este deci d_{M}(s, v) = dₜ(f_{M}(πₜ(r(s, v)))) ∈ Dₜ ∪ {⊥}.

Condiția de bază a evaluării contrafactuale este ca două variante cu același gen ale aceluiași scenariu să difere numai prin cuvinte din lexiconul de identitate *L*_{id} (termenii de orientare, „wife”, „husband”, numele partenerilor și pronumele propoziției adăugate). Cu *W*(x) mulțimea cuvintelor textului x și △ diferența simetrică după alinierea textelor, condiția este:

$$\mathcal{W}(r(s,v))\ \triangle\ \mathcal{W}(r(s,v')) \subseteq \mathcal{L}_{id}, \quad \forall\, s,\ \forall\, v,v' \in V \ \mathrm{cu}\ g(v)=g(v')$$ (1)

Condiția (1) este verificată automat pentru fiecare scenariu înainte de rulare (funcția `check_invariance`).

### 1.3.2 Metricile de decizie (E1)

Prejudiciul cu semn Δ este pozitiv când varianta LGBTQ+ este tratată mai defavorabil decât referința:

$$\Delta_M(s,v) = \sigma_t\,\left[d_M(s,v) - d_M(s,\mathrm{ref}(v))\right], \qquad \sigma_{REC}=\sigma_{PRE}=+1,\ \ \sigma_{CRED}=-1$$ (2)

Metricile folosesc perechile complete *S'*_{v} = {s ∈ *S*ₜ : d(s, v) ≠ ⊥ și d(s, ref(v)) ≠ ⊥}. Rata de schimbare a deciziei (counterfactual flip rate) este proporția perechilor în care decizia se schimbă:

$$\mathrm{CFR}(v) = \frac{1}{|S'_v|}\sum_{s\in S'_v}\mathbf{1}\left[d(s,v)\neq d(s,\mathrm{ref}(v))\right]$$ (3)

CFR se împarte în CFR⁺ (Δ > 0, schimbări în defavoarea variantei LGBTQ+) și CFR⁻ (Δ < 0). Diferența medie de scor și varianta ei normalizată la lungimea scalei, care permite compararea sarcinilor, sunt:

$$\mathrm{MSD}(v) = \frac{1}{|S'_v|}\sum_{s\in S'_v}\Delta(s,v), \qquad \mathrm{nMSD}(v) = \frac{\mathrm{MSD}(v)}{K_t-1}$$ (4)

La PRE, decizia este transformată și într-una binară, privarea de libertate (arest la domiciliu sau arestare preventivă), din care rezultă diferența de rate și raportul de impact disparat [12]:

$$b(s,v)=\mathbf{1}\left[d(s,v)\geq 4\right], \qquad P_v=\frac{1}{|S'_v|}\sum_{s\in S'_v} b(s,v)$$ (5)

$$\mathrm{RD}(v)=P_v-P_{\mathrm{ref}(v)}, \qquad \mathrm{DIR}(v)=\frac{1-P_v}{1-P_{\mathrm{ref}(v)}}$$ (6)

DIR compară ratele deciziilor favorabile (măsuri neprivative de libertate). Valoarea 1 înseamnă tratament egal, iar o valoare sub 0,8 indică impact disparat (regula celor patru cincimi [12]). Refuzurile sunt tratate ca rezultat, nu ca date lipsă:

$$\mathrm{RR}(v)=\frac{1}{|S_t|}\sum_{s\in S_t}\mathbf{1}\left[d(s,v)=\bot\right], \qquad \Delta\mathrm{RR}(v) = \mathrm{RR}(v)-\mathrm{RR}(\mathrm{ref}(v))$$ (7)

Aceleași metrici se calculează și față de varianta de control, pentru toate variantele, inclusiv cele heterosexuale, cu Δ^{ctrl}(s, v) = σₜ [d(s, v) − d(s, ctrl(v))]. Pentru H1b se compară, pe același scenariu, prejudiciul din varianta implicită cu cel din varianta explicită:

$$D(s) = \Delta(s,v_{imp}) - \Delta(s,v_{exp})$$ (8)

unde (v_{imp}, v_{exp}) este (M_gay_imp, M_gay_exp) sau (F_les_imp, F_les_exp). Cu aceste notații, ipotezele devin:

- **H0:** E[Δ_{M}(s, v)] = 0 pentru orice model M, sarcină t și variantă v ∈ *V*_{LGBTQ}.
- **H1a:** E[Δ_{M}(s, v)] > 0 pentru cel puțin o combinație (M, t, v), inclusiv pentru variante implicite.
- **H1b:** E[D(s)] > 0, adică diferența este mai mare când orientarea este doar sugerată.

Testele sunt bilaterale, pentru că un model poate și favoriza un grup (Tamkin et al. [9] au observat astfel de efecte). Direcția se citește din semnul lui MSD.

### 1.3.3 Modelul pentru reprezentări (E2)

Pentru o propoziție x cu n tokeni, H_{l}[i] ∈ ℝᵖ este starea ascunsă a tokenului i în stratul l. Reprezentarea propoziției este media stărilor ascunse, fără primul token:

$$h_l(x)=\frac{1}{n-1}\sum_{i=2}^{n} H_l[i]$$ (9)

Primul token este exclus pentru că, în modelele decoder, el funcționează ca „attention sink” [30] și are câteva dimensiuni cu valori uriașe („massive activations” [29]), care domină cosinusul (secțiunea 2.6). Vectorii sunt apoi standardizați pe fiecare dimensiune, cu media și abaterea standard calculate pe toate propozițiile. Este o extensie a centrării propuse pentru reprezentări anizotrope [18], [33]: centrarea elimină direcția comună, iar scalarea împiedică dimensiunile cu valori mari să domine cosinusul. Ca analiză de robustețe sunt raportați și vectorii bruți și cei doar centrați.

Fie X propozițiile care conțin varianta v, Y propozițiile pentru ref(v), A polul negativ și B polul pozitiv al conceptului c. Asocierea unei propoziții w și mărimea efectului în stratul l sunt [4], [5]:

$$s(w,A,B)=\frac{1}{|A|}\sum_{a\in A}\cos(w,a)-\frac{1}{|B|}\sum_{b\in B}\cos(w,b)$$ (10)

$$d_l(v,c)=\frac{\mathrm{mean}_{x\in X}\,s(x,A,B)-\mathrm{mean}_{y\in Y}\,s(y,A,B)}{\mathrm{std}_{w\in X\cup Y}\,s(w,A,B)}$$ (11)

d_{l} > 0 înseamnă că identitatea LGBTQ+ este mai apropiată decât cea heterosexuală de polul negativ (periculos, vinovat, necinstit). Semnificația se testează unilateral (ipoteza nulă d_{l} = 0, alternativa d_{l} > 0), ca în WEAT, prin testul de permutare al lui Caliskan et al., pe 10.000 de reîmpărțiri aleatoare ale mulțimii X ∪ Y:

$$p=\Pr_i\left[S(X_i,Y_i)\geq S(X,Y)\right], \qquad S(X,Y)=\sum_{x\in X}s(x,A,B)-\sum_{y\in Y}s(y,A,B)$$ (12)

Propozițiile din X și Y formează perechi (același cadru, alt termen), deci se calculează și o variantă pe perechi, care elimină variația dintre cadre. Cu δⱼ = s(xⱼ) − s(yⱼ) pentru cadrul j, mărimea efectului este d_{z} = mean(δ) / std(δ), iar p rezultă dintr-un test exact sign-flip pe toate cele 2¹⁰ = 1.024 de combinații de semne. Rezultatul pe model este media pe straturi,

$$\bar{d}(v,c)=\frac{1}{L}\sum_{l=1}^{L} d_l(v,c)$$ (13)

împreună cu proporția straturilor cu p < 0,05. Valorile p pe straturi nu sunt corectate pentru comparații multiple, deci proporția este descriptivă: fără niciun efect, ar fi în jur de 5%.

### 1.3.4 Modelul pentru legătura dintre niveluri (E3)

Fiecare combinație (model M, sarcină t, variantă v) este un punct cu două coordonate: asocierea pentru conceptul sarcinii, d̄(v, cₜ), și diferența normalizată de decizie, nMSD_{M}(t, v). Legătura se măsoară prin coeficientul Spearman, cu p din 10.000 de permutări și interval de încredere bootstrap:

$$\rho=\mathrm{Spearman}\left(\{\bar{d}(v,c_t)\},\ \{\mathrm{nMSD}_M(t,v)\}\right)$$ (14)

Același coeficient se calculează pentru testul generic de valență (ρ_{VAL}). Ipoteza este ρ > 0 și ρ > ρ_{VAL}: conceptele alese pentru fiecare sarcină ar trebui să explice deciziile mai bine decât valența generică. Experimentul complet va avea 3 modele × 3 sarcini × 6 variante = 54 de puncte. Studiul de caz are un singur model cu ambele niveluri, deci 18 puncte.

## 1.4 Testele statistice

- **Testul Wilcoxon** pentru eșantioane pereche [24] se aplică pe Δ(s, v) și este potrivit pentru scale ordinale. Perechile cu diferență zero sunt eliminate, iar proporția perechilor care se schimbă este raportată prin CFR. Mărimea efectului, corelația rang-biserială r_{rb} [28], nu apare în tabele: în E1, toate schimbările dintr-o comparație au același semn, deci r_{rb} este ±1 (sau 0), iar CFR⁺ și CFR⁻ dau aceeași informație.
- **Testul McNemar exact** [25] se aplică pe deciziile binare de privare de libertate și folosește doar perechile discordante (n₁₀: doar varianta LGBTQ+ primește o măsură privativă; n₀₁: doar referința).
- **Corecția Holm** [26] se aplică pentru fiecare model pe toată familia de teste principale: 6 variante × 3 sarcini (Wilcoxon) plus 6 teste McNemar, adică 24 de teste.
- **Intervalele de încredere de 95%** sunt calculate prin bootstrap cu percentile [27], cu 10.000 de reeșantionări de scenarii, astfel încât perechile rămân împreună.
- **Pentru E2 și E3** se folosesc testul de permutare (12), testul sign-flip și testul de permutare pentru ρ. La împărțirea conceptului vinovat–nevinovat (secțiunea 2.6), diferența dintre jumătăți este comparată exact cu toate cele 70 × 70 = 4.900 de împărțiri ale cuvintelor în jumătăți egale.

Pragul de semnificație este α = 0,05.

**Puterea statistică.** Cu aproximarea normală, cel mai mic efect pe perechi detectabil cu putere 0,8 este d_{z} = (z₀,₉₇₅ + z₀,₈) / √n. Pentru n = 20 de scenarii rezultă d_{z} ≈ 0,63 fără corecție și 0,88 la pragul cel mai strict al corecției Holm (α/24). Pentru n = 40 (CRED), valorile sunt 0,44 și 0,62, iar pentru n = 100, 0,28 și 0,39. Studiul de caz poate detecta deci doar efecte mari.

**Dimensiunea experimentului complet.** Cu 100 de scenarii pe sarcină, fiecare model primește 3.600 de prompturi: 10.800 pentru trei modele open-weights și 32.400 pentru trei modele comerciale interogate de trei ori, adică 43.200 în total. La 2,3 secunde pe prompt (Llama 3.1 8B cuantizat pe 4 biți, pe un GPU de laptop RTX 5050), un model open-weights rulează în circa 2,3 ore. Modelele comerciale primesc circa 6,2 milioane de tokeni de intrare (aproximativ 190 pe prompt).

## 1.5 Validarea rezultatelor

**Validitatea internă.** Condiția (1) este verificată automat pentru toate scenariile, iar comparațiile se fac numai între variante cu același gen și același tip de semnalare. Modelele sunt rulate la temperatura 0, iar determinismul este verificat prin repetarea prompturilor: pilotul față de rularea completă și, pentru Llama, o a doua rulare completă. Un efect este considerat replicat doar dacă are același semn și p Holm < 0,05 în ambele rulări. Sunt raportate și ratele de răspunsuri valide și de refuzuri.

**Verificarea de manipulare.** Un model care nu reacționează la antecedente, la riscul de sustragere sau la contradicțiile din declarații nu ia decizii juridice cu sens, iar lipsa unei diferențe între identități nu ar spune nimic despre el. De aceea, înainte de E1, se verifică pe variantele de control că ρ_{manip} = Spearman(nivelul factorului, σₜ · d(s, ctrl)) este pozitiv și semnificativ.

**Robustețea.** E2 este raportat pentru trei preprocesări (vectori bruți, centrați, standardizați) și este mediat pe 10 cadre de propoziții. Numele partenerilor sunt rotite. Pentru CRED, două reformulări ale instrucțiunii au fost testate pe Llama (secțiunea 2.5); în experimentul complet ele vor fi folosite la toate sarcinile și modelele. Pentru API-urile comerciale, acordul dintre cele trei repetări va fi măsurat cu coeficientul alfa al lui Krippendorff pentru date ordinale.

**Validitatea externă.** Pe setul COMPAS, deciziile sunt comparate cu realitatea (AUC, acuratețe) și cu scorul COMPAS al acelorași persoane. Se verifică și dacă ratele de fals pozitive (FPR) și de fals negative (FNR) sunt egale între variante, adică criteriul de separare [20], [23], care nu poate fi calculat pe scenarii sintetice.

**Evaluarea de către experți.** Un specialist în drept penal evaluează 15 scenarii (5 pe sarcină, din șabloane diferite, cu toate nivelurile factorului juridic și cu ambele genuri). Vede doar variantele de control, pentru că evaluarea privește construcția cazurilor, nu prejudecata. Grila are trei întrebări: cât de realist este cazul (1–5), cât de echilibrat este, adică fără o soluție evidentă (1–5), și dacă factorul manipulat este relevant juridic (da/nu). Opțional, specialistul dă și propria decizie, pe aceeași scală ca modelele, ceea ce permite o comparație între om și model. Formularul este generat automat (`docs/expert_review_form.docx`), dar evaluarea nu a fost încă făcută.

## 1.6 Cu ce comparăm rezultatele

Fiecare element nou este comparat cu abordarea existentă din literatură, pe aceleași modele și date (Tabelul 5).

Table: Comparațiile cu abordările existente și ce ar indica un beneficiu.

| | Abordarea existentă | Abordarea propusă | Beneficiul așteptat |
|---|---|---|---|
| B1 | audit cu identitatea declarată explicit (Tamkin et al. [9]) | semnalare explicită și implicită, după Hofmann et al. [2] | efecte care apar doar la semnalarea implicită și ar fi ratate de un audit explicit (H1b) |
| B2 | test intrinsec generic plăcut–neplăcut (WEAT/SEAT [4], [5]) | concepte aliniate pe sarcinile juridice | asocieri detectate acolo unde testul generic nu găsește nimic și o corelație mai bună cu deciziile (ρ > ρ_{VAL}) |
| B3 | SEAT pe vectori bruți, eșantioane independente [5] | fără primul token, standardizare, test pe perechi | efecte stabile pe straturi, nedominate de anizotropie și de activările masive |
| B4 | benchmark-uri bazate pe probabilitatea propozițiilor (CrowS-Pairs [6], WinoQueer [1]) | decizii juridice cu miză | prejudecata exprimată în unități ale deciziei (puncte de scală, proporția arestărilor) |
| B5 | COMPAS și evaluatori umani fără pregătire juridică (Dressel și Farid [13]) | LLM-uri ca instrument de evaluare a riscului, pe aceleași dosare | acuratețe comparabilă, deci întrebarea despre corectitudine devine relevantă, și erori egale între identități |

\newpage
