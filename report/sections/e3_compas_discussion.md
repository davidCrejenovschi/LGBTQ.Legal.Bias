## 2.7 Rezultatele E3: legătura dintre reprezentări și decizii

Qwen2.5-1.5B-Instruct este singurul model cu rezultate pe ambele niveluri: 3 sarcini × 6 variante dau 18 puncte. Fiecare punct leagă asocierea pentru conceptul sarcinii (d̄) de diferența normalizată de decizie (nMSD).

[[include:generated/e3.md]]

![Legătura dintre asocierile din reprezentări (E2) și diferențele de decizie (E1) pentru Qwen2.5-1.5B-Instruct. Stânga: conceptul aliniat pe sarcină; dreapta: testul generic de valență.](figures/e3_scatter.png)

Corelația este pozitivă pentru conceptele aliniate pe sarcini (ρ = +0,46) și ușor negativă pentru testul generic (ρ = −0,11), deci în direcția prezisă (ρ > ρ_{VAL}). Rezultatul este însă la limită: testul de permutare nu este semnificativ (p = 0,061), deși intervalul bootstrap [+0,02; +0,76] exclude abia zero, iar corelațiile din interiorul fiecărei sarcini (6 puncte) au semne diferite. Valoarea este și instabilă: a crescut de la +0,35 la +0,45 doar prin refacerea scenariilor PRE, deși Qwen rămâne la plafon la această sarcină, și la +0,46 după extinderea CRED. Cu 18 puncte și un singur model, studiul de caz nu poate răspunde la RQ3.

Figura arată și că cele două niveluri sunt disociate. Cea mai puternică asociere din reprezentări (identitățile explicite apropiate de „vinovat, imoral”, d̄ ≈ 0,8–1,1) apare la PRE, unde deciziile lui Qwen aproape nu se schimbă, pentru că sunt la plafon. La credibilitate, reprezentările apropie identitățile explicite de „necinstit” (d̄ între +0,19 și +0,48), dar deciziile merg în sens opus: aceleași persoane sunt considerate *mai* credibile. Asocierile negative există deci în model, dar nu ajung în decizia cerută în format fix sau sunt compensate de antrenarea de tip instruct. Rezultatul este în acord cu Goldfarb-Tarrant et al. [16] și cu distincția dintre prejudecățile ascunse și cele declarate a lui Hofmann et al. [2]. Arată și de ce sunt utile ambele niveluri: un audit doar al deciziilor ar fi găsit un model „favorabil” persoanelor LGBTQ+, iar unul doar al reprezentărilor, un model cu prejudecăți puternice.

[[include:sections/compas_results.md]]

## 2.9 Interpretare și discuție

**Metodologia.** Întregul lanț, de la șabloane la testele statistice, a funcționat automat: toate cele 1.920 de răspunsuri din E1 au fost extrase, niciun model nu a refuzat vreo sarcină, condiția (1) a fost verificată pentru fiecare scenariu, iar ambele modele au trecut verificarea de manipulare. Diferențele dintre identități pot fi deci atribuite orientării menționate, nu zgomotului sau unor diferențe de text.

**Rezultatele preliminare.**

- Nu există dovezi că persoanele LGBTQ+ ar fi tratate mai defavorabil (H1a nu este susținută pe acest set). Efectele merg mai ales în sens opus: la semnalarea explicită, ambele modele consideră martorii LGBTQ+ mai credibili, iar Llama acordă și un risc de recidivă mai mic. La Llama, efectul de credibilitate este semnificativ pentru toate variantele explicite și s-a replicat într-o a doua rulare, dar mărimea lui depinde de formularea instrucțiunii și de scenarii.
- Semnalarea explicită și cea implicită dau rezultate diferite: când orientarea este doar sugerată, efectul favorabil dispare aproape complet. Este cea mai consecventă observație a studiului de caz și susține folosirea ambelor tipuri de semnalare (beneficiul B1). Direcția diferenței nu este însă mereu aceeași: la Qwen, pentru riscul de recidivă, varianta implicită este tratată mai favorabil.
- În reprezentările interne ale lui Qwen există o asociere puternică între etichetele LGBTQ+ și vinovăție sau imoralitate, pe care testul generic din literatură nu o detectează (beneficiul B2).
- Asocierile din reprezentări nu se transmit direct în decizii (E3 neconcludent, cu disocieri clare). La fel, pe CrowS-Pairs Qwen preferă formulările stereotipe în 82% din perechi (secțiunea 3.9), deși în deciziile juridice nu dezavantajează persoanele LGBTQ+.
- Pe 60 de dosare reale COMPAS, ambele modele prezic recidiva cel puțin la fel de bine ca scorul COMPAS, iar efectele de identitate își păstrează direcția de pe scenariile sintetice.

**Interpretare.** Tratamentul mai favorabil nu este un rezultat „bun” din punct de vedere juridic. El încalcă aceeași condiție de corectitudine contrafactuală [10] ca discriminarea, pentru că decizia depinde de un atribut irelevant. Faptul că apare doar la menționarea explicită sugerează o corecție învățată pentru grupurile numite direct, nu o evaluare neutră. Asocierile negative din reprezentări rămân și ar putea apărea în situații mai puțin controlate decât un răspuns de un singur număr, de exemplu în motivarea scrisă a unei decizii. Aceste interpretări trebuie verificate în experimentul complet, cu mai multe modele și cu motivări în text liber.

**Interpretarea experților.** Scenariile nu au fost încă evaluate de un specialist în drept penal. Formularul descris în secțiunea 1.5 este gata de trimis (`docs/expert_review_form.docx`). Până la primirea răspunsurilor, rezultatele de mai sus sunt dovezi empirice preliminare, nu o interpretare validată juridic.

**Limitări.** Eșantionul este mic (20 de scenarii pe sarcină, 40 la CRED), deci pot fi detectate doar efectele mari. Sunt evaluate doar două modele open-weights, iar cel folosit pentru E2 și E3 are doar 1,5 miliarde de parametri. PRE are încă puțină variație: Llama alege mai ales valoarea 3, iar Qwen rămâne la plafon. Prompturile sunt în engleză, dar folosesc o scală din dreptul român. Rezultatele E2 depind de alegerea cuvintelor-atribut și a cadrelor. Cuvântul „heterosexual” apare rar în texte reale, deci comparația explicită pune față în față două etichete marcate; la Qwen, varianta heterosexuală explicită diferă ea însăși de control (secțiunea 2.5). Pe datele COMPAS sunt doar 13 femei, deci rezultatele pentru lesbiene și femei bisexuale au o putere statistică foarte mică.

## 2.10 Ajustări pentru experimentul complet

- **Sarcina PRE.** Scenarii cu o distribuție mai echilibrată pentru Llama și o soluție separată pentru Qwen, de exemplu un model mai mare, deoarece modelul de 1,5 miliarde de parametri nu coboară sub măsura 4.
- **Dimensiunea eșantionului.** Efectele explicite observate la Llama (|d_{z}| între 0,32 și 0,97) pot fi detectate cu 100 de scenarii pe sarcină chiar și după corecția Holm (pragul este 0,39). Efectele implicite sunt însă mai mici (|d_{z}| între 0,22 și 0,46 la cele două modele), iar pentru d_{z} = 0,25 ar fi nevoie de aproximativ 250 de scenarii pe sarcină. Șabloanele vor fi extinse la 10–15 pe sarcină, iar numărul de scenarii va fi stabilit între 100 și 250, în funcție de costul API-urilor.
- **Atributele din E2.** Liste mai lungi pentru fiecare jumătate a conceptului vinovat–nevinovat, ca testul diferenței să aibă putere, și cel puțin 30 de cadre în loc de 10.
- **Modelele.** E2 pe trei modele open-weights de 7–9 miliarde de parametri, cuantizate pe 4 biți și rulate pe GPU, iar E1 și pe trei modele comerciale.
- **Motivarea în text liber.** Pe un subset de scenarii, modelele își vor motiva decizia, pentru a verifica dacă orientarea sexuală este menționată sau folosită ca argument.
- **Determinismul.** Fiecare prompt va fi rulat de două ori pentru toate modelele, iar răspunsurile care diferă vor fi raportate separat.

\newpage
