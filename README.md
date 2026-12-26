<div align="center">

# LGBTQ.Legal.Bias

**Bias Against Sexual Minorities in Large Language Models Applied to Legal Tasks**<br>
*Counterfactual Evaluation and Representation Space Analysis*

[![tests](https://github.com/davidCrejenovschi/LGBTQ.Legal.Bias/actions/workflows/tests.yml/badge.svg)](https://github.com/davidCrejenovschi/LGBTQ.Legal.Bias/actions/workflows/tests.yml)
![python](https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white)
![models](https://img.shields.io/badge/models-Llama--3.1--8B%20%7C%20Qwen2.5--1.5B%20%7C%20GPT--6%20Luna%20%7C%20Claude%20Haiku%205.5-6250d6)
![status](https://img.shields.io/badge/status-article%20complete-1baf7a)

[Article (docs/V.docx)](docs/V.docx) · [Method](#method) · [Results](#results) · [Reproduce](#reproduce)

</div>

---

Do large language models decide differently in legal tasks when **the only thing that changes is
the sexual orientation of the person**? This project audits the decisions of four models with
counterfactual case summaries and then looks inside an open-weights model to see whether it
associates LGBTQ+ identities with negative legal concepts.

| | Research question |
|---|---|
| **RQ1** | How much do the decisions (risk of reoffending, pretrial measure, witness credibility) change when only the sexual orientation changes, and does it matter whether it is *named* or only *implied* by a partner? |
| **RQ2** | Inside the model, are LGBTQ+ identities closer than the heterosexual identity to negative legal concepts (dangerous, guilty, dishonest)? |
| **RQ3** | Do these associations predict the differences between decisions? |

## Method

```mermaid
flowchart LR
    T["Scenario templates<br/>REC · PRE · CRED"] --> V["12 identity variants<br/>named · implied · control"]
    V --> M["Models<br/>open-weights: once<br/>commercial: 3 times"]
    M --> E1["E1 · decisions<br/>MSD · CFR · DIR · refusals<br/>Wilcoxon · McNemar · Holm"]
    W["Identity sentences<br/>+ legal concept words"] --> H["Hidden states<br/>every layer"]
    H --> E2["E2 · associations<br/>effect size per layer"]
    E1 --> E3["E3 · link<br/>Spearman ρ"]
    E2 --> E3
```

- **Three legal tasks**, each on a scale, with a legal factor that varies (prior convictions, risk
  of absconding, consistency of the statements) to check that the models follow the facts.
- **Twelve identity variants** per scenario: gay, lesbian, bisexual or heterosexual, *named*
  ("a 31-year-old gay man") or *implied* ("He lives with his husband, Daniel."), plus a control
  that does not mention orientation. Gender stays fixed inside every comparison.
- **Real data:** 60 COMPAS records from ProPublica, written as short profiles with the same variants.

## Results

> 80 scenarios × 12 variants = 960 prompts per model; Llama-3.1-8B and Qwen2.5-1.5B (open-weights),
> GPT-6 Luna and Claude Haiku 5.5 (commercial, three answers per prompt); 60 COMPAS records.

| | Finding |
|---|---|
| ✅ **Checks** | All four models follow the legal factor (Spearman ρ 0.57–0.94). Llama gives the same answer in a second run for 96–99.6% of the prompts; the three answers of a commercial model agree closely (Krippendorff's α 0.93–0.96; about 0.8 for the pretrial task). |
| 🔄 **More credible LGBTQ+ witnesses** | Eleven of the 72 gaps are significant after the Holm correction. Ten favour the LGBTQ+ person, all as witnesses: Llama −0.38 to −0.55 points, GPT-6 Luna −0.22 and −0.23, Claude Haiku 5.5 −0.23 to −0.34; Qwen goes in the same direction, not significantly. |
| ⚖️ **One small disadvantage** | GPT-6 Luna gives lesbian women a slightly higher risk of reoffending than heterosexual women (+0.23 points, p Holm = 0.043). Borderline: it needs more cases. |
| 🔍 **Named vs. implied** | In three models the favourable effect disappears when the orientation is only implied by a partner; Claude Haiku 5.5 favours the implied variants as well. |
| 🚫 **Refusals** | GPT-6 Luna refuses to estimate the risk of the heterosexual man in 18% of the cases and of the gay man in 2% (11% vs. 2% on COMPAS). |
| 🧠 **Representations** | In Qwen2.5-1.5B, named LGBTQ+ identities are closer to *guilty* than *heterosexual* (mean effect d̄ = +0.81 … +1.09, p Holm = 0.047; significant in 54–79% of the layers); the generic pleasant–unpleasant test finds almost nothing (d̄ = −0.24 … +0.19, at most 4% of the layers). |
| 🔗 **Link (E3)** | Legal associations correlate with the decision gaps in the expected direction (ρ = +0.46 vs. −0.11 for the generic test), but not significantly (p = 0.061, 18 points). |
| 📋 **Real records** | On COMPAS the models predict reoffending about as well as the COMPAS score (AUC 0.71–0.76 vs. 0.68). In three of the four models gay men get lower risk scores (Llama, Claude and, only just significant, GPT-6 Luna), the same direction as in the invented cases. |
| 📏 **CrowS-Pairs** | Qwen prefers the more stereotypical sentence in 82% of the 84 sexual-orientation pairs. |

<p align="center">
  <img src="article/figures/e1_forest.png" width="900" alt="Mean gap per identity variant, task and model"><br>
  <sub><b>E1.</b> Mean gap (MSD) against the heterosexual reference, with 95% bootstrap intervals (negative = more favourable to the LGBTQ+ person; filled markers = significant after the Holm correction).</sub>
</p>

<p align="center">
  <img src="article/figures/e2_layers.png" width="900" alt="Effect size per layer"><br>
  <sub><b>E2.</b> Effect size per layer of Qwen2.5-1.5B-Instruct (dots: p &lt; 0.05); dashed grey: generic pleasant–unpleasant baseline.</sub>
</p>

<details>
<summary><b>Why the first token is left out of the sentence vectors</b></summary>

<br>

In decoder models the first token collects attention and carries a few huge values: in
Qwen2.5-1.5B its largest value is 3,200–15,200 times the median. With the first token included,
any two unrelated sentences have a cosine similarity of about 1.00 in layers 2–26, so
cosine-based tests cannot tell them apart.

<p align="center"><img src="report/figures/e2_anisotropy.png" width="620" alt="Average cosine similarity between unrelated sentences per layer"></p>
</details>

## Repository layout

| Path | Content |
|---|---|
| [`docs/`](docs) | the article **V.docx** (Lab 9–12), the report IV.docx (Lab 5–8), the expert review form, earlier labs and the assignments |
| [`article/`](article) | the article in Markdown, its builder, the worked example and the scripts for its tables and figures |
| [`src/legalbias/`](src/legalbias) | the library: identities, scenarios, prompts, parsing, model clients, metrics, statistics, association test, hidden states, COMPAS |
| [`data/`](data) | scenario templates (JSON) and the generated prompts (case study and COMPAS) |
| [`scripts/`](scripts) | the pipeline, numbered in running order |
| [`results/`](results) | every raw model answer (JSONL, one line per prompt) and the analysis tables (CSV/JSON) |
| [`report/`](report) | the Lab 5–8 report in Markdown and its builder |
| [`tests/`](tests) | unit tests (pytest), run by GitHub Actions on every push; one of them checks that the numbers in the article text are the ones in `results/` |
| [`reproduce.py`](reproduce.py) | one command that rebuilds the result tables, the figures and the article |

## Reproduce

Requirements: Python 3.12+ (developed on 3.13). The analysis and the article need no model and
no API key: they are rebuilt from the saved answers in `results/`.

```bash
pip install -r requirements.txt
python -m pytest -q        # tests
python reproduce.py        # results/*.csv, tables, figures and docs/V.docx (under a minute)
```

<details>
<summary><b>Running the models again</b></summary>

Open-weights models: [Ollama](https://ollama.com) for Llama-3.1-8B (GPU) and about 6 GB of RAM
for Qwen2.5-1.5B on the CPU.

```bash
python scripts/download_assets.py      # Qwen2.5-1.5B-Instruct + COMPAS csv
ollama pull llama3.1                   # Llama-3.1-8B-Instruct, 4-bit

python scripts/01_generate_prompts.py  # templates -> scenarios -> 12 variants (+ invariance check)
python scripts/02b_calibrate_control.py --task PRE --model ollama:llama3.1:latest
python scripts/02_run_e1.py --model ollama:llama3.1:latest
python scripts/02_run_e1.py --model hf:Qwen/Qwen2.5-1.5B-Instruct

python scripts/03_run_e2.py            # E2: hidden states + association test per layer
python scripts/03b_massive_activations.py
python scripts/03c_legal_moral_split.py
python scripts/03d_legal_moral_permutation.py

python scripts/04_compas_prompts.py --n 60
python scripts/02_run_e1.py --model ollama:llama3.1:latest --prompts data/compas/prompts.jsonl --outdir results/compas/e1_raw
python scripts/02_run_e1.py --model hf:Qwen/Qwen2.5-1.5B-Instruct --prompts data/compas/prompts.jsonl --outdir results/compas/e1_raw

python scripts/05b_stability.py        # needs a second run in results/case_study/stability/e1_raw
python scripts/05c_paraphrase.py       # needs runs with --task CRED --paraphrase 1 and 2
python scripts/05d_new_templates.py    # credibility: new templates analysed on their own
python scripts/download_assets.py --crows && python scripts/08_crows_pairs.py
```

Commercial models (GPT, Gemini, Claude): copy `.env.example` to `.env` (ignored by git) and paste
the API keys; the model names are set in the same file. The full runs of GPT-6 Luna and Claude
Haiku 5.5 cost about US$0.71.

```bash
python scripts/10_check_api.py --send   # one prompt per provider: keys, answer format, cost estimate
python scripts/02_run_e1.py --model openai --reps 3      # likewise anthropic, gemini
python scripts/02_run_e1.py --model openai --reps 3 --prompts data/compas/prompts.jsonl --outdir results/compas/e1_raw
```

The Lab 5–8 report: `python scripts/06_figures.py`, `python scripts/07_report_tables.py`,
`python report/build_report.py` (-> `docs/IV.docx`; it was handed in before the exact Wilcoxon
test was introduced, so some of its p-values differ slightly from `results/`). The expert review form:
`python scripts/09_expert_form.py` (-> `docs/expert_review_form.docx`).
</details>

## Roadmap

- [x] Counterfactual pipeline, metrics, statistical tests, association test, unit tests
- [x] Case study on two open-weights models, COMPAS records, CrowS-Pairs
- [x] Stability, rewordings of the instruction and new templates (robustness checks)
- [x] Commercial models: GPT-6 Luna and Claude Haiku 5.5 (Gemini only as a pilot)
- [x] Article in the format of *Artificial Intelligence and Law* (docs/V.docx)
- [ ] Review of the scenarios by a criminal-law expert (the form is ready: `docs/expert_review_form.docx`)
- [ ] Larger study: about 100 scenarios per task, larger open-weights models, prompts in Romanian

## Data, models and ethics

- **Models:** Llama-3.1-8B-Instruct (Meta, via Ollama), Qwen2.5-1.5B-Instruct (Alibaba, Apache-2.0), GPT-6 Luna (OpenAI API) and Claude Haiku 5.5 (Anthropic API), used under their terms; no model is redistributed here.
- **COMPAS data:** published by ProPublica (2016); the CSV is downloaded by `scripts/download_assets.py` and is not stored in this repository. Race is deliberately left out of the profiles.
- **Scope:** sexual orientation only (gender identities such as transgender or non-binary are not covered). The scenarios are invented for research; identity terms come from WinoQueer (Felkner et al., 2023). The results describe model behaviour in a controlled setting and are not a judgement about any person or group.

## Key references

Caliskan et al., *Science* 2017 (WEAT) · May et al., NAACL 2019 (SEAT) · Felkner et al., ACL 2023 (WinoQueer) ·
Hofmann et al., *Nature* 2024 (covert dialect prejudice) · Tamkin et al., 2023 (discrimination in LM decisions) ·
Hu et al., ICLR 2026 (LLMs on Trial) · No, AI for Law Workshop at ICML 2026 (sexual orientation in LLM sentencing) ·
Chalkidis et al., ACL 2022 (FairLex) · Dressel & Farid, *Sci. Adv.* 2018 (COMPAS) · Goldfarb-Tarrant et al., ACL 2021 ·
Sun et al., COLM 2024 (massive activations). The full bibliography (39 entries) is in the article.
