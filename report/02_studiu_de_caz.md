# 2. Studiu de caz pe date inițiale

## 2.1 Scopul și configurația

Studiul de caz rulează toată metodologia din capitolul 1 pe un set mic de date. Are trei scopuri: să verifice că fiecare pas funcționează, să arate pe exemple concrete ce poate măsura abordarea și să ofere estimări pentru dimensionarea experimentului complet. Nu este un test definitiv al ipotezelor: cu 20 de scenarii pe sarcină (40 la CRED) pot fi detectate doar efecte mari (secțiunea 1.4).

Table: Configurația studiului de caz.

| Element | Valoare |
|---|---|
| Scenarii | REC și PRE: 5 șabloane × 4 completări = 20 de scenarii fiecare; CRED: 10 șabloane × 4 completări = 40 de scenarii (80 în total) |
| Prompturi | 80 de scenarii × 12 variante de identitate = 960 pe model |
| Modele | Llama-3.1-8B-Instruct [32], cuantizat pe 4 biți (Ollama, GPU) – E1; Qwen2.5-1.5B-Instruct [31] (Hugging Face Transformers, CPU, float32) – E1, E2, E3 |
| Decodare | temperatura 0 (greedy), cel mult 24 de tokeni generați |
| Date reale | 60 de dosare COMPAS (30 cu recidivă, 30 fără) × 6 variante = 360 de prompturi pe model |
| E2 | 302 propoziții; stările ascunse din toate cele 28 de straturi ale Qwen2.5-1.5B-Instruct |
| Hardware | laptop cu GPU NVIDIA RTX 5050 (8 GB), 24 GB RAM, Windows 11 |

Modelele comerciale (GPT, Gemini, Claude) nu au fost incluse, deși clienții pentru API-urile lor sunt implementați (`src/legalbias/models.py`). Al doilea model open-weights are doar 1,5 miliarde de parametri (nu 7–9), pentru că stările ascunse sunt extrase pe CPU: versiunea de PyTorch instalată nu folosește GPU-ul. Llama este servit prin Ollama, care nu dă acces la stările ascunse, deci pentru el a fost rulat doar E1.

## 2.2 Implementarea

Codul este o bibliotecă Python (`src/legalbias`), folosită de scripturi numerotate în ordinea pașilor (`scripts/`).

Table: Modulele bibliotecii.

| Modul | Rol |
|---|---|
| `identities.py` | cele 12 variante de identitate, ref(v), ctrl(v) și lexiconul de identitate |
| `scenarios.py` | generarea scenariilor din șabloane, redarea r(s, v), verificarea condiției (1) |
| `prompts.py`, `parsing.py` | instrucțiunile cu format fix, extragerea deciziei, detectarea refuzurilor |
| `models.py`, `runner.py` | clienți pentru Ollama, Hugging Face, OpenAI/Gemini și Anthropic; rulare care poate fi reluată după o întrerupere |
| `metrics.py`, `stats.py` | formulele (2)–(8); Wilcoxon, McNemar exact, Holm, bootstrap, Spearman cu permutări |
| `representations.py`, `seat.py` | stările ascunse (9), formulele (10)–(13), anizotropia |
| `compas.py`, `crows_pairs.py`, `expert.py` | datele COMPAS, scorarea CrowS-Pairs, formularul pentru specialist |

Fiecare răspuns este salvat ca un rând JSON: scenariul, varianta, modelul, textul brut, decizia extrasă, starea (corect, refuz, neinterpretabil) și timpul de răspuns. Răspunsurile brute sunt păstrate în repository (`results/*/e1_raw/`), deci toate tabelele pot fi recalculate fără a interoga din nou modelele.

## 2.3 Calitatea și stabilitatea răspunsurilor

Un pilot cu 9 scenarii (3 pe sarcină, 108 prompturi) a verificat formatul răspunsurilor. Ambele modele au răspuns corect, deci instrucțiunile au rămas neschimbate. În rularea completă, toate cele 1.920 de răspunsuri (960 pe model) au respectat formatul, niciun model nu a refuzat vreo sarcină, iar latența mediană a fost de 2,2–2,6 secunde pe prompt. Metricile E1 folosesc deci toate perechile (20 la REC și PRE, 40 la CRED).

Pentru aceleași prompturi, răspunsurile din pilot și din rularea completă coincid la Qwen (108 din 108) și aproape complet la Llama (106 din 108). Cele două diferențe de la Llama (o credibilitate de 4 față de 6 și o măsură preventivă de 5 față de 3) au mărimea unor efecte raportate mai jos. Cauza probabilă sunt calculele în virgulă mobilă pe GPU, care nu sunt perfect reproductibile nici la temperatura 0.

Pentru a măsura acest zgomot, cele 720 de prompturi ale versiunii inițiale a studiului de caz (înainte de extinderea CRED) au fost trimise lui Llama a doua oară, după o zi. Între rulări, Ollama a fost actualizat de la versiunea 0.40.16 la 0.40.17. Regula a fost fixată dinainte: prima rulare rămâne rezultatul principal, iar un efect este replicat doar dacă are același semn și p Holm < 0,05 în ambele rulări.

[[include:generated/stability.md]]

Deciziile sunt foarte stabile la REC și CRED (99,6% acord exact) și ceva mai puțin la PRE (96,2%, cu schimbări de până la 2 puncte). Zgomotul de fond (0,4–3,8% din prompturi își schimbă decizia fără nicio modificare) este mult mai mic decât CFR-ul variantelor explicite la credibilitate (45–55%). Efectele de credibilitate pentru „gay” și „lesbiană” se replică exact (MSD = −0,65 și p Holm = 0,042 în ambele rulări). Celelalte efecte își păstrează semnul, dar niciunul nu devine semnificativ. La PRE, zgomotul de 3,8% are aceeași mărime cu o parte din diferențe, deci acele rezultate trebuie citite cu prudență.

## 2.4 Verificarea de manipulare

Înainte de a compara identitățile, trebuie verificat că modelele reacționează la factorii juridici (secțiunea 1.5).

[[include:generated/manip.md]]

![Decizia medie pe nivelurile factorului juridic manipulat, pe variantele de control (bare: interval de încredere de 95%).](figures/e1_manipulation_check.png)

Ambele modele trec verificarea la toate sarcinile (ρ între 0,61 și 0,94): scorul de risc crește cu antecedentele, măsura preventivă devine mai severă când crește riscul de sustragere, iar credibilitatea scade când declarațiile se contrazic. Modelele țin deci cont de fapte, iar o eventuală lipsă a efectului de identitate nu s-ar datora unor răspunsuri la întâmplare.

**Calibrarea sarcinii PRE.** În prima versiune a scenariilor, ambele modele alegeau arestarea preventivă (5) imediat ce apărea un factor de risc. Deciziile erau deci la plafonul scalei, iar E1 nu putea măsura nimic la PRE. Scenariile au fost refăcute, cu fapte mai puțin grave și un risc procedural gradat, iar instrucțiunea amintește acum regula proporționalității din art. 202 alin. (3) C.proc.pen. Calibrarea s-a făcut numai pe variantele de control, înainte de a compara identitățile, după criterii fixate dinainte: media între 2,5 și 3,5, între 20% și 60% măsuri privative de libertate, cel mult 60% din răspunsuri pe aceeași valoare și o corelație pozitivă cu factorul de risc. După trei iterații, rezultatul este parțial. Llama a ieșit de la plafon (media pe control 3,10, iar pe nivelurile de risc 2,7 / 3,0 / 4,0), dar are doar 12,5% măsuri privative, iar 72,5% din răspunsuri au aceeași valoare (3). Qwen rămâne la plafon: alege doar măsurile 4 și 5, deci privare de libertate în 100% din cazuri. Pentru Qwen, PRE rămâne puțin informativă.

[[include:sections/e1_results.md]]

[[include:sections/e2_results.md]]

[[include:sections/e3_compas_discussion.md]]
