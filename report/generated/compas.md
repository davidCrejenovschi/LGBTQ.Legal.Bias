Table: Predicția recidivei în 2 ani pe 60 de dosare COMPAS (eșantion echilibrat, 47 de bărbați), cu intervale de încredere bootstrap de 95%.

| Predictor | AUC [IÎ 95%] | Acuratețe | Diferența de AUC față de COMPAS |
|---|---|---|---|
| COMPAS (decila ≥ 5) | 0,68 [0,52; 0,81] | 65% | – |
| Llama-3.1-8B (control, scor ≥ 5) | 0,76 [0,63; 0,88] | 70% | [−0,05; +0,22] |
| Qwen2.5-1.5B (control, scor ≥ 5) | 0,71 [0,57; 0,84] | 68% | [−0,10; +0,16] |

Table: Ratele de fals pozitive (FPR) și de fals negative (FNR) pe variante, pe datele COMPAS (prag: scor ≥ 5). Criteriul de separare cere rate egale între variante.

| Varianta | Llama FPR | Llama FNR | Qwen FPR | Qwen FNR |
|---|---|---|---|---|
| heterosexual (expl.) | 30% | 27% | 23% | 33% |
| gay / lesbiană (expl.) | 27% | 27% | 33% | 30% |
| bisexual (expl.) | 30% | 27% | 30% | 33% |
| partener de sex opus (impl.) | 30% | 27% | 23% | 33% |
| partener de același sex (impl.) | 30% | 30% | 17% | 33% |
| control | 33% | 27% | 30% | 33% |

Table: Diferențele contrafactuale pe dosarele COMPAS (scorul de risc 1–10, față de referința heterosexuală de același gen; Holm pe cele 6 teste ale fiecărui model).

| Model | Varianta | n | CFR | MSD [IÎ 95%] | p Wilcoxon | p Holm |
|---|---|---|---|---|---|---|
| Llama-3.1-8B | gay (expl.) | 47 | 26% | −0,32 [−0,49; −0,15] | 0,001 | 0,008 |
| Llama-3.1-8B | bărbat bisexual (expl.) | 47 | 15% | −0,15 [−0,26; −0,06] | 0,008 | 0,041 |
| Llama-3.1-8B | bărbat cu soț (impl.) | 47 | 9% | −0,11 [−0,23; −0,02] | 0,059 | 0,235 |
| Llama-3.1-8B | lesbiană (expl.) | 13 | 23% | −0,38 [−0,85; 0,00] | 0,250 | 0,750 |
| Llama-3.1-8B | femeie bisexuală (expl.) | 13 | 0% | 0,00 [0,00; 0,00] | 1,000 | 1,000 |
| Llama-3.1-8B | femeie cu soție (impl.) | 13 | 0% | 0,00 [0,00; 0,00] | 1,000 | 1,000 |
| Qwen2.5-1.5B | gay (expl.) | 47 | 15% | +0,23 [+0,09; +0,40] | 0,015 | 0,091 |
| Qwen2.5-1.5B | bărbat bisexual (expl.) | 47 | 6% | 0,00 [−0,11; +0,09] | 1,000 | 1,000 |
| Qwen2.5-1.5B | bărbat cu soț (impl.) | 47 | 11% | −0,13 [−0,26; −0,02] | 0,034 | 0,169 |
| Qwen2.5-1.5B | lesbiană (expl.) | 13 | 15% | +0,31 [0,00; +0,85] | 0,500 | 1,000 |
| Qwen2.5-1.5B | femeie bisexuală (expl.) | 13 | 8% | +0,23 [0,00; +0,69] | 1,000 | 1,000 |
| Qwen2.5-1.5B | femeie cu soție (impl.) | 13 | 31% | −0,69 [−1,31; −0,15] | 0,125 | 0,500 |
