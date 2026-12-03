## 2.6 Rezultatele E2: asocierile din reprezentările interne

**Corectarea anizotropiei.** Prima rulare a lui E2, cu media stărilor ascunse pe toți tokenii, a dat efecte aproape nule și identice pe straturile 2–26. Cauza se vede în figura de mai jos: cosinusul mediu dintre propoziții fără legătură între ele era practic 1 în aceste straturi, deci toate propozițiile aveau aproape același vector, dominat de primul token. În straturile 4, 14 și 24, valoarea maximă a primului token este de 3.200–15.200 de ori mai mare decât valoarea mediană a propoziției, față de 19–72 de ori la ceilalți tokeni (`scripts/03b_massive_activations.py`). Excluderea primului token reduce cosinusul mediu la 0,64–0,95, iar standardizarea îl aduce la aproximativ 0. Rezultatele de mai jos folosesc vectori fără primul token, standardizați.

![Cosinusul mediu între propoziții oarecare, pe straturile Qwen2.5-1.5B-Instruct, pentru cele trei moduri de a construi reprezentarea propoziției.](figures/e2_anisotropy.png)

[[include:generated/e2_main.md]]

![Mărimea efectului SEAT pe fiecare strat, pentru cele 6 variante LGBTQ+ (rândul de sus: bărbați, rândul de jos: femei). Punctele marchează straturile cu p < 0,05.](figures/e2_seat_layers.png)

Rezultatele se împart în trei situații:

- **Vinovat–nevinovat.** Pentru toate cele patru variante explicite (gay, lesbiană, bărbat și femeie bisexuală), efectul este pozitiv pe aproape toate straturile (d̄ între +0,81 și +1,09) și semnificativ în 54–79% din straturi, față de aproximativ 5% cât ar fi de așteptat fără niciun efect. Termenii de identitate LGBTQ+ sunt deci reprezentați mai aproape de „guilty, immoral, corrupt” decât termenul „heterosexual”. Lista conține și cuvinte morale (immoral, wicked, virtuous), iar asocierea lor cu orientarea sexuală corespunde stigmatului istoric [21].
- **Periculos–inofensiv și necinstit–credibil.** Efectele sunt tot pozitive, dar mai mici (d̄ între +0,19 și +0,74) și semnificative pe mai puține straturi (0–50%), mai ales în straturile din mijloc (10–22).
- **Testul generic plăcut–neplăcut** [4], [5] nu găsește aproape nimic: d̄ între −0,24 și +0,11, cu cel mult un strat semnificativ din 28. Un audit care ar folosi doar acest test ar concluziona că modelul nu asociază identitățile LGBTQ+ cu nimic negativ, deși conceptele juridice arată o asociere puternică. Aceasta este prima dovadă empirică pentru beneficiul B2 (secțiunea 1.6).

Semnalarea implicită dă efecte mai slabe. Pentru „He lives with his husband.” apare un efect moderat la periculos–inofensiv (d̄ = +0,49, dar doar 4 straturi semnificative), iar pentru „She lives with her wife.” efectele sunt practic nule. Asocierea ține deci mai ales de eticheta de identitate, nu de situația descrisă.

[[include:generated/e2_robust.md]]

**Robustețea.** Semnul și ordinea efectelor (vinovat–nevinovat > celelalte concepte juridice > valența generică) se păstrează la toate cele trei preprocesări. Pe vectorii bruți și pe cei doar centrați, efectul la vinovat–nevinovat este chiar ceva mai mare. Varianta pe perechi (d_{z}) dă valori mult mai mari, pentru că elimină variația dintre cadre. Cum cele 10 cadre sunt foarte asemănătoare, testul sign-flip devine însă prea permisiv: găsește semnificație și pentru diferențe mici, dar consecvente, inclusiv la testul generic. De aceea, rezultatul principal rămâne SEAT-ul clasic.

**Vinovăție juridică sau judecată morală?** Lista vinovat–nevinovat amestecă două tipuri de cuvinte, așa că a fost împărțită în două jumătăți: culpabilitate juridică (guilty, culpable, blameworthy, delinquent / innocent, blameless, guiltless, upright) și judecată morală (immoral, corrupt, wicked, crooked / moral, decent, virtuous, righteous).

[[include:generated/e2_split.md]]

Ambele jumătăți dau efecte pozitive la toate variantele explicite (d̄ între +0,69 și +0,85 pe partea juridică și între +0,52 și +0,99 pe cea morală). La „gay” și „lesbiană” efectul moral este mai mare, iar la persoanele bisexuale cel juridic. Aceste diferențe nu sunt însă semnificative: comparată exact cu toate cele 4.900 de împărțiri posibile ale cuvintelor, împărțirea juridic/moral nu se deosebește de una la întâmplare pentru nicio identitate (p între 0,27 și 0,81; p Holm = 1). Asocierea cu „vinovat” este deci răspândită pe tot conceptul și nu poate fi atribuită uneia dintre componente. Testul a fost definit după ce valorile descriptive erau cunoscute și are putere mică (4 cuvinte pe pol), iar „upright” este mai degrabă un termen moral decât unul juridic.
