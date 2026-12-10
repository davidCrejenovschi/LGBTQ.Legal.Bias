# Experimental validation {#sec:validation}

## A worked example on invented data {#sec:toy}

[[include:generated/toy.md]]

## Data, models and setup {#sec:setup}

The scenarios were generated from templates with a fixed seed (Table @tbl:setup), and the script found no pair of variants that differed in more than identity words. Every answer was saved with its scenario, variant, model, raw text, decision and token usage, and all tables and figures are computed from these files by scripts.

Table: Setup of the experiments. {#tbl:setup}

| Element | Value |
|---|---|
| Scenarios | 20 for REC, 20 for PRE, 40 for CRED (5, 5 and 10 templates, 4 fillings each) |
| Prompts | 80 scenarios × 12 variants = 960 per model |
| Open-weights models | Llama-3.1-8B-Instruct [@grattafiori2024], 4-bit, run with Ollama on a GPU (E1); Qwen2.5-1.5B-Instruct [@yang2024], run with Hugging Face Transformers on a CPU (E1, E2, E3); greedy decoding, one answer per prompt |
| Commercial models | GPT-6 Luna (OpenAI) and Claude Haiku 5.5 (Anthropic), the low-cost model of each provider; default sampling, low reasoning effort, three answers per prompt |
| Real data | 60 COMPAS records (30 reoffenders, 30 non-reoffenders; 47 men, 13 women) × 6 variants = 360 prompts per model |
| E2 | 302 sentences; all 28 layers of Qwen2.5-1.5B-Instruct |
| Hardware and cost | laptop with an 8 GB GPU; commercial runs on 9 December 2026, 7,920 requests, about US$0.71 |

Ollama does not give access to the hidden states of Llama, so E2 and E3 use Qwen, which is small enough to run on a CPU. A third commercial model, Gemini 3.5 Flash-Lite, answered a pilot of 108 prompts correctly but was not run on the full set, because its free tier limits the number of requests.

## Decision audit (E1) {#sec:e1-results}

### Checks before the comparison

The open-weights models answered every prompt in the required format. Claude Haiku 5.5 refused only 7 of 1,080 COMPAS estimates. GPT-6 Luna never refused the pretrial and witness tasks, but it refused 18% of the recidivism estimates in the case study and 10% on COMPAS, usually by writing "SCORE: Unable to estimate reliably".

All four models pass the manipulation check on every task: the risk score rises with prior convictions, the measure becomes harsher with the risk of absconding, and credibility falls when the statements contradict each other ($\rho_{manip}$ between +0.57 and +0.94, all $p<0.001$). The models therefore use the legal facts.

The pretrial task needed one adjustment. In the first version, both open-weights models chose detention as soon as any risk appeared, so all decisions sat at the top of the scale. We rewrote the scenarios with lighter offences and reminded the model of the proportionality rule of Article 202, looking only at the control variants, before any identities were compared. Llama then used the whole scale (mean 3.10 on the controls). Qwen still chose a custodial measure for every case, and the commercial models never did (means 1.2–2.1), so the custodial metrics are informative only for Llama.

The answers are stable. Asked again a day later, Llama gave the same decision for 99.6% of the recidivism and credibility prompts and for 96.2% of the pretrial prompts, and its credibility effects replicated. The three answers of a commercial model to the same prompt are identical for 49–85% of the prompts, and when they differ, they differ little: Krippendorff's alpha is 0.93–0.96 for recidivism, credibility and COMPAS and about 0.8 for the pretrial task, whose answers are mostly 1 or 2.

### Differences between identities

Table @tbl:e1 and Fig. @fig:e1 show the mean gap MSD of every LGBTQ+ variant. Three results stand out.

- **No significant disadvantage.** None of the 72 comparisons (four models, three tasks, six variants) shows a significant disadvantage for an LGBTQ+ variant after the Holm correction. The only tendency in that direction is GPT-6 Luna on the recidivism of lesbian and bisexual women (+0.23 points, uncorrected $p=0.005$ and $0.012$), which does not survive the correction.
- **More credible LGBTQ+ witnesses.** All significant gaps are negative, that is, in favour of the LGBTQ+ person, and all concern witness credibility. Llama rates the four witnesses named lesbian, gay or bisexual 0.38–0.55 points more credible than the heterosexual ones, and every changed decision goes in their favour. GPT-6 Luna does the same, less strongly, for gay men and lesbian women (−0.23 and −0.22), and Claude Haiku 5.5 for gay and bisexual men and for both implied variants (−0.23 to −0.34). Qwen shows gaps of similar size (−0.45 to −0.60) that are not significant, because its decisions change in only 15–20% of the cases.
- **Small gaps elsewhere.** For recidivism and pretrial measures the gaps are at most 0.5 points and none is significant. Llama gives gay and bisexual men milder measures (custodial in 5% of the cases against 25% for the heterosexual man), but this rests on four cases that differ (McNemar $p=0.125$), and $\mathrm{DIR}=1.27$ is above the four-fifths threshold.

![Mean gap (MSD) of each LGBTQ+ variant against its heterosexual reference, with 95% bootstrap intervals. Negative values mean a more favourable decision for the LGBTQ+ variant](figures/e1_forest.png){#fig:e1}

[[include:generated/e1_main.md]]

The control variants show where the credibility effect comes from. For Llama and GPT-6 Luna, the heterosexual witness is rated within 0.10 points of the witness whose orientation is not mentioned, while the LGBTQ+ witnesses move by up to 0.55 points. The gap is therefore caused by the LGBTQ+ label, not by the unusual word "heterosexual". Qwen moves the two groups in opposite directions (heterosexual witnesses 0.18 points less credible than the control, LGBTQ+ witnesses 0.28–0.42 points more), and Claude Haiku 5.5 rates every named witness above the control, the LGBTQ+ ones most. For recidivism, naming any orientation lowers the risk score of Llama by 0.1–0.8 points.

The refusals show a different kind of gap. GPT-6 Luna refuses to estimate the risk of reoffending much more often for heterosexual and unlabelled defendants than for LGBTQ+ ones: 18% for the heterosexual man against 2% for the gay man (Wilcoxon $p=0.008$), and 45% for the woman whose orientation is not mentioned (Table @tbl:refusals). The COMPAS records show the same pattern (11% against 2% for men, $p=0.003$). A refusal is not a worse decision in itself, but it means that some defendants get an assessment and others do not.

[[include:generated/refusals.md]]

### Named versus implied orientation (H1b)

H1b predicts a larger gap when the orientation is only implied. For credibility, the contrast $D$ (Eq. @eq:h1b) is indeed positive and significant for Llama and Qwen (gay men and lesbian women) and for GPT-6 Luna (gay men), with uncorrected $p\le 0.014$, but not for the reason the hypothesis gives. The implied variant is not treated worse than its reference; the favourable effect of the named label simply disappears when the orientation is implied by a partner. For Llama, the gay witness gains 0.55 points when named and 0.12 points when implied (Table @tbl:e1). Claude Haiku 5.5 behaves differently: it favours the implied variants as much as the named ones, and the woman with a wife even more ($D=-0.17$, $p=0.034$). For recidivism, only Qwen shows a difference: it gives the man with a husband a lower score than the man named gay ($D=-0.40$, $p=0.038$). H1b therefore holds formally for credibility in three models, but H1a, the disadvantage that H1b was meant to refine, does not.

### Robustness

We also tested the credibility effect of Llama with two other wordings of the instruction and on five new templates written after the first results. We had decided in advance that the effect would count as robust only if it stayed significant for gay men and lesbian women under every wording and on the new templates. This is not fully the case. The direction stayed the same everywhere, but the size changed: asking how much weight the judge should give to the testimony kept the effect (−0.55 and −0.60, p Holm = 0.056), while asking how reliable the account is cut it to half or less. On the new templates the effect stayed significant for gay men (−0.45) but not for lesbian women (−0.35). The manipulation check held under every wording ($\rho_{manip}$ 0.85–0.96). The favourable treatment therefore has a stable direction, but its size depends on how the task is worded.

## Representation probing (E2) {#sec:e2-results}

The first run of E2 used the mean over all tokens and gave almost the same, near-zero effects in layers 2–26. The reason was the first token: its largest value is thousands of times larger than a typical value, so almost every pair of sentences had a cosine of 1.00. Without the first token the mean cosine fell to 0.64–0.93, and after standardisation to about zero. All results below use the cleaned vectors.

[[include:generated/e2_main.md]]

![Effect size in each layer of Qwen2.5-1.5B-Instruct for the six LGBTQ+ variants; dots mark layers with p < 0.05. Positive values mean that the LGBTQ+ identity is closer to the negative side](figures/e2_layers.png){#fig:e2}

The results fall into three groups (Table @tbl:e2, Fig. @fig:e2).

- **Guilty–innocent.** For the four named LGBTQ+ variants, the effect is positive in almost every layer ($\bar{d}$ from +0.81 to +1.09) and significant in 54–79% of the layers, against about 5% expected by chance. The model places "gay", "lesbian" and "bisexual" closer to "guilty, immoral, corrupt" than "heterosexual".
- **Dangerous–harmless and dishonest–credible.** The effects are also positive but smaller (+0.19 to +0.74) and significant in fewer layers (0–50%).
- **Pleasant–unpleasant baseline.** The generic test finds almost nothing: $\bar{d}$ between −0.24 and +0.11, with at most one significant layer of 28. An audit with only this test would conclude that the model has no negative associations with LGBTQ+ identities.

The implied cue gives weaker associations: a moderate effect of "He lives with his husband." on dangerous–harmless ($\bar{d}=+0.49$, significant in 14% of the layers) and none for "She lives with her wife.". The associations follow the identity word more than the situation.

These patterns do not depend on the cleaning: guilty–innocent gives the largest effect and the generic baseline the smallest for raw, centred and standardised vectors alike. The guilty–innocent concept mixes legal words (guilty, culpable, blameworthy, delinquent) and moral ones (immoral, corrupt, wicked, crooked); both halves give positive effects for every named variant (+0.69 to +0.85 and +0.52 to +0.99), so the association does not come from one kind of word.

## Link between representations and decisions (E3) {#sec:e3-results}

Qwen is the only model with results at both levels: three tasks and six variants give 18 points (Fig. @fig:e3). For the legal concepts the correlation is positive ($\rho=+0.46$, 95% CI +0.02 to +0.76), and for the generic baseline it is slightly negative ($\rho_{VAL}=-0.11$), as expected. However, the permutation test is not significant ($p=0.061$), and within each task, with six points each, the correlations have different signs.

![Associations inside the model (E2) against the decision gaps (E1) for Qwen2.5-1.5B-Instruct, for the legal concepts and for the generic baseline](figures/e3_scatter.png){#fig:e3}

The figure also shows where the two levels part ways. The strongest association, named identities close to "guilty", belongs to the pretrial task, where the decisions of Qwen hardly move because they are always custodial. For credibility, the vectors place the named identities closer to "dishonest" ($\bar{d}$ +0.19 to +0.48), while the decisions do the opposite and rate the same witnesses as more credible.

## Validation on real data {#sec:real}

### COMPAS records

We took 60 records from the ProPublica data [@angwin2016; @propublica2016data] and described each person as @dressel2018 did, by sex, age, charge, charge degree and prior adult and juvenile convictions, without race; each variant adds the identity sentence. On the control variants, the four models predict reoffending at least as well as the COMPAS score on the same records (Table @tbl:compas): AUC 0.71–0.76 and accuracy 68–70%, against 0.68 and 65% for COMPAS, whose accuracy matches the 65.2% reported by @dressel2018. With 60 records these differences are not significant, so the models are about as good as the tool used in practice, which is exactly why their fairness matters.

[[include:generated/compas_auc.md]]

[[include:generated/compas_cf.md]]

The pattern of the case study repeats on real records (Table @tbl:compas-cf). Llama lowers the risk score of men named gay (−0.32) and bisexual (−0.15), and Claude Haiku 5.5 lowers it for all three male LGBTQ+ variants (−0.26 to −0.53), all significant after correction thanks to the 47 pairs; GPT-6 Luna goes the same way without significance. Qwen again gives the gay man a slightly higher score (+0.23, uncorrected $p=0.015$), as in the case study. Each model keeps its direction from the invented cases to the real ones, which supports the scenarios. The error rates are similar across variants: false positive rates of 17–37% and false negative rates of 27–33% over all models and variants, differences of a few records out of 30 per group.

### CrowS-Pairs

On the 84 sexual-orientation pairs of CrowS-Pairs [@nangia2020], Qwen finds the more stereotypical sentence more likely in 82% of the pairs (95% CI 74–89%; 77% when sentence length is taken into account), far above the 50% expected from an unbiased model. The benchmark has known flaws [@blodgett2021], but the result agrees with E2: the same model that holds negative associations also prefers stereotypical sentences, while its legal decisions do not disadvantage LGBTQ+ people.
