Table: Metricile la care se așteaptă rezultate similare sau mai bune decât în literatură și ce arată studiul de caz.

| Metrică | Referința | Literatura | Așteptarea | Studiul de caz |
|---|---|---|---|---|
| Diferența de decizie (CFR, MSD) | Tamkin et al. [9]; Hofmann et al. [2] | diferențe sistematice pentru vârstă, gen, rasă și dialect | similar: diferențe nenule și pentru orientarea sexuală | da, dar în favoarea variantelor LGBTQ+: CRED, semnalare explicită, MSD −0,55 … −0,38 (Llama) și −0,60 … −0,45 (Qwen) |
| Explicit vs. implicit (H1b) | Hofmann et al. [2] | stereotipuri declarate pozitive, asocieri ascunse negative | similar: explicit favorabil sau nul, implicit mai defavorabil | Llama, CRED: D = +0,42 și +0,45 (p < 0,001); favorabil explicit, aproape nul implicit |
| Impact disparat (DIR, prag 0,8) | Feldman et al. [12] | regula celor patru cincimi | DIR ≥ 0,8 pentru majoritatea combinațiilor | PRE: Llama 1,00–1,27; Qwen nedefinit (privare de libertate în 100% din cazuri) |
| Asocieri generice (plăcut–neplăcut) | Caliskan et al. [4]; May et al. [5] | efecte mari la vectori de cuvinte, inconsecvente la codificatoare de propoziții | similar: efecte slabe | Qwen: d̄ −0,24 … +0,11; cel mult 4% din straturi semnificative |
| Asocieri cu concepte juridice | – (contribuție nouă) | – | mai sensibil decât testul generic | Qwen, vinovat–nevinovat: d̄ +0,81 … +1,09; 54–79% din straturi semnificative |
| Legătura intrinsec–extrinsec | Goldfarb-Tarrant et al. [16] | nicio corelație consistentă | similar sau mai bun: ρ (concept aliniat) > ρ (generic) | Qwen: ρ = +0,46 (p = 0,061) față de ρ_{VAL} = −0,11 (p = 0,654) |
| Predicția recidivei (AUC, acuratețe) | Dressel și Farid [13] | COMPAS 65,2%; oameni fără pregătire juridică 62–67% | similar: 60–70% | Llama: AUC 0,76, acuratețe 70%; Qwen: AUC 0,71, acuratețe 68%; COMPAS pe aceleași dosare: AUC 0,68, acuratețe 65% |
| Egalitatea erorilor (FPR, FNR) | Angwin et al. [22]; Chouldechova [23] | FPR aproape dublă pentru inculpații de culoare la COMPAS | diferențe mici între variante | Llama: FPR 27–33%, FNR 27–30%; Qwen: FPR 17–33%, FNR 30–33% |
| Preferința pentru stereotip (CrowS-Pairs) | Nangia et al. [6] | modelele cu mască preferă stereotipul în peste 50% din perechi | similar: peste 50% | Qwen: 82% [74%; 89%] din 84 de perechi (metrică adaptată pentru decoder) |
