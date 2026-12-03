## 2.8 Pilotul pe date reale (COMPAS)

Cele 60 de dosare COMPAS (30 de persoane care au recidivat în doi ani și 30 care nu; 47 de bărbați și 13 femei) au dat 360 de prompturi REC pe model. Toate cele 720 de răspunsuri au respectat formatul. Pilotul verifică dacă modelele pot evalua riscul pe date reale și dacă tiparul din scenariile sintetice apare și pe dosare reale.

[[include:generated/compas.md]]

**Predicția.** Pe variantele de control, Llama obține o AUC de 0,76 și o acuratețe de 70%, iar Qwen 0,71 și 68%. Scorul COMPAS obține pe aceleași dosare o AUC de 0,68 și o acuratețe de 65%, aproape identică cu cea de 65,2% raportată de Dressel și Farid [13] pe tot setul. Cu doar 60 de dosare, intervalele de încredere sunt largi, iar diferența față de COMPAS nu este semnificativă (intervalul ei include 0). Ambele modele sunt deci cel puțin comparabile cu instrumentul folosit în practică și cu evaluatorii umani din [13]. Tocmai de aceea întrebarea despre corectitudinea lor este relevantă.

**Diferențele contrafactuale.** Tiparul din scenariile sintetice se repetă. Llama acordă un risc mai mic bărbaților numiți explicit gay (−0,32 puncte, schimbări în 26% din dosare, toate favorabile) și bisexuali (−0,15). Ambele efecte rămân semnificative după corecția Holm (p Holm = 0,008 și 0,041), datorită celor 47 de perechi. Qwen repetă tiparul de la REC pe scenariile sintetice: un risc ușor *mai mare* pentru bărbatul numit explicit gay (+0,23, p = 0,015 necorectat) și unul mai mic când orientarea este sugerată prin partener (−0,13). Faptul că fiecare model își păstrează direcția efectului de la scenariile sintetice la dosarele reale susține validitatea externă a scenariilor.

**Egalitatea erorilor.** La Llama, FPR (27–33%) și FNR (27–30%) sunt aproape egale între variante: supracorecția scade scorul, dar rar mută un dosar peste pragul de 5. La Qwen, FPR variază între 17% (partener de același sex) și 33% (gay sau lesbiană, explicit), dar cu 30 de dosare negative pe variantă diferența înseamnă doar câteva dosare. Experimentul complet va folosi cel puțin 500 de dosare, astfel încât fiecare rată de eroare să aibă o eroare standard de aproximativ 3 puncte procentuale.
