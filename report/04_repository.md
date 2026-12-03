# 4. Repository-ul de cod și istoricul modificărilor

Codul, datele de intrare, răspunsurile brute ale modelelor, rezultatele și sursele acestui document sunt într-un repository git:

`https://github.com/davidCrejenovschi/LGBTQ.Legal.Bias`

Documentul este generat din fișiere Markdown (`report/`) cu `report/build_report.py`, deci fiecare modificare a textului apare în istoric ca diferență de text. Tabelele cu rezultate sunt generate direct din fișierele de rezultate (`scripts/07_report_tables.py`), deci cifrele din document sunt aceleași cu cele calculate. Cele 67 de teste unitare (pytest) rulează automat pe GitHub la fiecare `push`.

Table: Structura repository-ului.

| Director | Conținut |
|---|---|
| `src/legalbias/` | biblioteca proiectului (secțiunea 2.2) |
| `scripts/` | pașii metodologiei, numerotați în ordinea rulării; comenzile sunt în `README.md` |
| `data/` | șabloanele scenariilor, propozițiile pentru E2, prompturile generate (960 pentru studiul de caz, 360 pentru COMPAS) și scenariile selectate pentru specialist |
| `results/` | răspunsurile brute (JSONL) și tabelele de analiză (CSV, JSON) |
| `report/` | capitolele acestui document (Markdown), tabelele și figurile generate |
| `docs/` | acest document (`IV.docx`), formularul pentru specialist și rapoartele anterioare |
| `tests/`, `.github/workflows/` | testele unitare și rularea lor automată |

Tabelul de mai jos este generat din `git log`.

[[include:generated/git_log.md]]
