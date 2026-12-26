"""Rebuild every result table, the figures and the article from the saved model answers.

No model and no API key are needed; it takes less than a minute.

    python reproduce.py
"""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent
STEPS = [
    "scripts/05_analyze.py",         # raw answers -> results/*.csv (E1, E3, COMPAS)
    "scripts/05b_stability.py",      # the second run of Llama
    "scripts/05c_paraphrase.py",     # other wordings of the credibility question
    "scripts/05d_new_templates.py",  # the credibility cases written later, on their own
    "article/toy_example.py",        # worked example of Sect. 3.1
    "article/make_tables.py",        # tables of the article
    "article/make_figures.py",       # figures of the article
    "article/build_article.py",      # docs/V.docx
]

for step in STEPS:
    print(f"\n== {step}", flush=True)
    subprocess.run([sys.executable, str(ROOT / step)], cwd=ROOT, check=True)
print("\nDone: docs/V.docx")
