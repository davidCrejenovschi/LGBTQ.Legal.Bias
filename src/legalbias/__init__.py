"""legalbias - counterfactual audit of sexual-orientation bias in LLM legal decisions.

Modules
-------
identities      the 12 identity variants and the reference mapping ref(v)
scenarios       scenario templates, slot filling, counterfactual rendering
prompts         task instructions with a fixed answer format
parsing         extraction of the decision from the raw answer, refusal detection
models          clients: Ollama, Hugging Face (local), OpenAI, Gemini, Anthropic
env             API keys and model names from .env
runner          resumable querying loop, JSONL storage
metrics         tables of E1: MSD, CFR, DIR, refusals, H1b, repeated runs
stats           exact Wilcoxon and McNemar tests, Holm, bootstrap, Spearman, Krippendorff
seat            WEAT/SEAT effect size, permutation tests, standardisation
representations hidden-state extraction (mean pooling, all layers)
compas          real recidivism records (ProPublica COMPAS) -> scenarios
crows_pairs     stereotype preference on CrowS-Pairs (sexual orientation)
expert          form for the review of the scenarios by a jurist
"""

__version__ = "0.1.0"
